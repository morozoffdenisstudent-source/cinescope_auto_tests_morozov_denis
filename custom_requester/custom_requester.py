import json
import logging
import os
from pydantic import BaseModel
from constants.constants import GREEN, RED, RESET

class CustomRequester:
    base_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    def __init__(self, session, base_url):
        self.session = session
        self.base_url = base_url
        self.headers = self.base_headers.copy()
        self.session.headers.update(self.base_headers)
        self.logger = logging.getLogger(__name__)

    def send_request(self, method, endpoint, data=None, params=None, expected_status=200,  need_logging=True,  **kwargs):
        url = f"{self.base_url}{endpoint}"

        if isinstance(data, BaseModel):
            data = json.loads(data.model_dump_json(exclude_unset=True))
        response = self.session.request(method, url, json=data, params=params, **kwargs)

        if need_logging:
            self.log_request_and_response(response)

        if isinstance(expected_status, int):
            expected_status = (expected_status,)

        if response.status_code not in expected_status:
            raise ValueError(
                f"Unexpected status code: {response.status_code}. Expected: {expected_status}, Response: {response.text}"
            )

        return response

    def _update_session_headers(self, headers: dict):
        self.session.headers.update(headers)

    def _pop_session_header(self, header, new_value):
        self.session.headers.pop(header, new_value)

    def reset_headers(self):

        self.session.headers.clear()
        self.session.headers.update(self.base_headers)

    def log_request_and_response(self, response):

        try:
            request = response.request
            headers = " \\\n".join([f"-H '{header}: {value}'" for header, value in request.headers.items()])
            full_test_name = f"pytest {os.environ.get('PYTEST_CURRENT_TEST', '').replace(' (call)', '')}"

            body = ""
            if hasattr(request, 'body') and request.body is not None:
                if isinstance(request.body, bytes):
                    body = request.body.decode('utf-8')
                elif isinstance(request.body, str):
                    body = request.body
                body = f"-d '{body}' \n" if body != '{}' else ''

            self.logger.info(
                f"{GREEN}{full_test_name}{RESET}\n"
                f"curl -X {request.method} '{request.url}' \\\n"
                f"{headers} \\\n"
                f"{body}"
            )

            response_status = response.status_code
            is_success = response.ok
            response_data = response.text
            if not is_success:
                self.logger.info(f"\tRESPONSE:"
                                 f"\nSTATUS_CODE: {RED}{response_status}{RESET}"
                                 f"\nDATA: {RED}{response_data}{RESET}")
        except Exception as e:
            self.logger.info(f"\nLogging went wrong: {type(e)} - {e}")
