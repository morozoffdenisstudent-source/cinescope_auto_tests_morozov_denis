import requests

from conftest import test_movie_info, unauthenticated_api_manager, admin_api_manager, api_manager
from custom_requester.custom_requester import CustomRequester
import pytest
import os
from dotenv import load_dotenv
from utils.data_generator import DataGenerator

load_dotenv()

class TestMoviesApi:

    def test_get_movies(self, unauthenticated_api_manager):
        response = unauthenticated_api_manager.movies_api.get_movie_posters().json()

        assert 'movies' in response
        assert 'count' in response
        assert 'page' in response
        assert 'pageSize' in response
        assert 'pageCount' in response
        assert response['page'] == 1
        assert response['pageSize'] == 10


    def test_get_filtered_movies(self, unauthenticated_api_manager, test_filters):
        response = unauthenticated_api_manager.movies_api.get_movie_posters(params=test_filters)
        response_data = response.json()

        for movie_poster in response_data['movies']:
            assert movie_poster['price'] <= test_filters['maxPrice']
            assert movie_poster['location'] == test_filters['locations']


    def test_create_movie(self, admin_api_manager, test_movie_info):
        response = admin_api_manager.movies_api.create_movie(test_movie_info)
        response_data = response.json()

        assert test_movie_info['name'] == response_data['name']
        assert test_movie_info['price'] == response_data['price']
        assert test_movie_info['description'] == response_data['description']
        assert test_movie_info['location'] == response_data['location']
        assert test_movie_info['genreId'] == response_data['genreId']
        assert test_movie_info['published'] == response_data['published']


    def test_get_movie_info(self, api_manager, created_movie):
        movie_id = created_movie['id']
        response = api_manager.movies_api.get_movie_info(movie_id)
        response_data = response.json()

        assert response_data['id'] == movie_id
        assert response_data['name'] == created_movie['name']



    def test_delete_movie(self, admin_api_manager, created_movie):
        movie_id = created_movie['id']
        response = admin_api_manager.movies_api.delete_movie(movie_id)
        response_data = response.json()

        assert response_data['id'] == movie_id
        assert admin_api_manager.movies_api.get_movie_info(movie_id, expected_status=404).status_code == 404


    def test_update_movie(self, admin_api_manager, created_movie, test_part_movie_info):
        movie_id = created_movie['id']
        old_movie_data = created_movie
        response = admin_api_manager.movies_api.update_movie(movie_id, test_part_movie_info)
        updated_movie_info = response.json()

        assert updated_movie_info['name'] == test_part_movie_info['name']
        assert updated_movie_info['imageUrl'] == test_part_movie_info['imageUrl']
        assert updated_movie_info['price'] == test_part_movie_info['price']
        assert updated_movie_info['description'] == test_part_movie_info['description']
        assert updated_movie_info['genreId'] == old_movie_data['genreId']
        assert updated_movie_info['published'] == old_movie_data['published']
        assert updated_movie_info['location'] == old_movie_data['location']


    def test_get_movie_posters_with_wrong_filters(self, api_manager):
        params = {"pageSize": DataGenerator.generate_random_negative_number(), "page": DataGenerator.generate_random_negative_number(), "locations": DataGenerator.generate_random_city()}
        api_manager.movies_api.get_movie_posters(expected_status=400, params=params)


    def test_create_movie_being_unauthenticated_user(self, unauthenticated_api_manager, test_movie_info):
        unauthenticated_api_manager.movies_api.create_movie(test_movie_info, expected_status=401)


    def test_create_movie_being_user_without_administrator_rights(self, api_manager, authenticated_user, test_movie_info):
        api_manager.movies_api.create_movie(test_movie_info, expected_status=403)


    def test_create_duplicate_movie(self, admin_api_manager, created_movie):

        admin_api_manager.movies_api.create_movie(created_movie, expected_status=409)


    def test_create_movie_with_wrong_data(self, admin_api_manager, test_wrong_movie_info):
        admin_api_manager.movies_api.create_movie(test_wrong_movie_info, expected_status=400)


    def test_get_not_existing_movie_info(self, api_manager, deleted_movie):
        movie_id = deleted_movie['id']
        api_manager.movies_api.get_movie_info(movie_id, expected_status=404)


    def test_delete_movie_being_unauthenticated_user(self, unauthenticated_api_manager, created_movie):
        movie_id = created_movie['id']
        unauthenticated_api_manager.movies_api.delete_movie(movie_id, expected_status=401)


    def test_delete_movie_being_user_without_administrator_rights(self, api_manager, authenticated_user, created_movie):
        movie_id = created_movie['id']
        api_manager.movies_api.delete_movie(movie_id, expected_status=403)


    def test_delete_not_existing_movie(self, admin_api_manager, deleted_movie):
        movie_id = deleted_movie['id']
        admin_api_manager.movies_api.delete_movie(movie_id, expected_status=404)


    def test_update_movie_being_unauthenticated_user(self, unauthenticated_api_manager, created_movie, test_part_movie_info):
        movie_id = created_movie['id']
        unauthenticated_api_manager.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=401)


    def test_update_movie_being_user_without_administrator_rights(self, api_manager, authenticated_user, created_movie, test_part_movie_info):
        movie_id = created_movie['id']
        response = api_manager.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=403)


    def test_update_not_existing_movie(self, admin_api_manager, deleted_movie, test_part_movie_info):
        movie_id = deleted_movie['id']
        admin_api_manager.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=404)


    def test_update_movie_with_wrong_data(self, admin_api_manager, created_movie, test_wrong_part_movie_info):
        movie_id = created_movie['id']
        admin_api_manager.movies_api.update_movie(movie_id, test_wrong_part_movie_info, expected_status=400)
















