import pytest
from rest_framework.test import APIClient
from model_bakery import baker
from django.urls import reverse

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def course_factory():
    def _factory(*arg, **kwargs):
        return baker.make('Course',*arg,  **kwargs)
    return _factory

@pytest.fixture
def student_factory():
    def _factory(**kwargs):
        return baker.make('Student', **kwargs)
    return _factory


@pytest.mark.django_db
def test_retrieve_first_course(api_client, course_factory):
    course = course_factory(_quantity=1)
    course_obj = course[0] if isinstance(course, list) else course

    url = reverse('courses-detail', args=[course_obj.id])
    response = api_client.get(url)

    assert response.status_code == 200
    data = response.json()
    assert data['id'] == course_obj.id
    assert data['name'] == course_obj.name


@pytest.mark.django_db
def test_list_courses(api_client, course_factory):
    # Создаем три курса
    courses = course_factory(_quantity=3)
    url = reverse('courses-list')
    response = api_client.get(url)

    assert response.status_code == 200
    data = response.json()

    # Ожидаем, что вернулось список объектов
    assert isinstance(data, list)
    assert len(data) >= 3


@pytest.mark.django_db
def test_filter_courses_by_id(api_client, course_factory):
    # Создаем несколько курсов
    courses = course_factory(_quantity=3)
    target = courses[1]

    url = reverse('courses-list')
    response = api_client.get(url, {'id': target.id})

    assert response.status_code == 200
    data = response.json()
    # Ожидаем, что результат содержит один курс с нужным id
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]['id'] == target.id


@pytest.mark.django_db
def test_filter_courses_by_name(api_client, course_factory):
    # Создаем курсы с известными именами
    course_factory(name='Mathematics')
    course_factory(name='Physics')
    course_factory(name='Mathematics')

    url = reverse('courses-list')
    response = api_client.get(url, {'name': 'Mathematics'})

    assert response.status_code == 200
    data = response.json()
    # Проверяем, что все возвращаемые курсы имеют нужное имя
    assert isinstance(data, list)
    for item in data:
        assert item['name'] == 'Mathematics'


@pytest.mark.django_db
def test_create_course(api_client):
    payload = {
        'name': 'Chemistry'
    }

    url = reverse('courses-list')
    response = api_client.post(url, data=payload, format='json')

    assert response.status_code == 201
    data = response.json()
    assert 'id' in data
    assert data['name'] == payload['name']


@pytest.mark.django_db
def test_update_course(api_client, course_factory):
    # Создаем курс через фабрику
    course = course_factory(name='Biology')

    payload = {
        'name': 'Advanced Biology'
    }

    url = reverse('courses-detail', args=[course.id])
    response = api_client.patch(url, data=payload, format='json')

    assert response.status_code in (200, 204)
    # Если возвращается обновленный объект
    if response.status_code == 200:
        data = response.json()
        assert data['name'] == payload['name']
    else:
        # Дополнительно можно проверить через GET
        get_resp = api_client.get(url)
        assert get_resp.status_code == 200
        assert get_resp.json()['name'] == payload['name']


@pytest.mark.django_db
def test_delete_course(api_client, course_factory):
    course = course_factory(name='ToDelete')  # может вернуть список
    course_obj = course[0] if isinstance(course, list) else course

    url = reverse('courses-detail', args=[course_obj.id])
    response = api_client.delete(url)

    assert response.status_code in (204, 202)

    get_resp = api_client.get(url)
    assert get_resp.status_code == 404
