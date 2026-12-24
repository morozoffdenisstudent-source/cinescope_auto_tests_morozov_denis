import random
from faker import Faker
import rstr
import string

faker = Faker("en_US")

class DataGenerator:

    @staticmethod
    def generate_random_email():
        return faker.email()

    @staticmethod
    def generate_random_password():
        number = random.randint(9, 20)
        password = faker.password(length=number, special_chars=False)
        return password

    @staticmethod
    def generate_random_name():
        return faker.name()

    @staticmethod
    def generate_random_price():
        return random.randint(101, 1000)

    @staticmethod
    def generate_random_description():
        return faker.sentence()

    @staticmethod
    def generate_random_location():
        return random.choice(('SPB','MSK'))

    @staticmethod
    def generate_random_genre_id(movie_ids):

        genre_id = random.choice(movie_ids)
        return genre_id

    @staticmethod
    def generate_random_movie_name():
        return faker.sentence(nb_words=4)

    @staticmethod
    def generate_random_city():
        return faker.city()

    @staticmethod
    def generate_random_img_url():
        return faker.image_url()

    @staticmethod
    def generate_random_negative_number():
        return random.randint(-100, -1)

    @staticmethod
    def generate_random_page_size():
        return random.randint(1, 10)

    @staticmethod
    def generate_random_page_number():
        return random.randint(1, 20)

    @staticmethod
    def generate_random_min_price():
        return random.randint(1, 500)

    @staticmethod
    def generate_random_max_price():
        return random.randint(501, 1000)

    @staticmethod
    def generate_user_data() -> dict:
        from uuid import uuid4

        return {
            'id': f'{uuid4()}',  # генерируем UUID как строку
            'email': DataGenerator.generate_random_email(),
            'full_name': DataGenerator.generate_random_name(),
            'password': DataGenerator.generate_random_password(),
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now(),
            'verified': False,
            'banned': False,
            'roles': '{USER}'
        }

    @staticmethod
    def generate_random_int(n):
        return random.randint(1, n)