from fastapi import status

from src.api.schema.message import MessageAcknowledge


def test_422_send_message_admin_no_body(client, admin_bearer):
    resp = client.post('/message/send', headers=admin_bearer)

    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_403_send_message_user_no_body(client, user_bearer_1):
    resp = client.post('/message/send', headers=user_bearer_1)

    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_422_send_message_admin_with_body_wrong_number_format(client, admin_bearer):
    body = {
        'message': 'hello1',
        'event_id': 100,
        'phone_numbers': ['wrong format']
    }
    resp = client.post('/message/send', headers=admin_bearer, json=body)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_201_send_message_admin_with_body_correct_format(client, admin_bearer):
    body = {
        'message': 'hello2',
        'event_id': 100,
        'phone_numbers': ['+639000000001', '09000000002', '0900 000 0003', '0900-000-0004']
    }
    parsed_numbers = ['9000000001', '9000000002', '9000000003', '9000000004']

    resp = client.post('/message/send', headers=admin_bearer, json=body)
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.json()['phone_numbers'] == parsed_numbers


def test_409_send_message_admin_duplicate_event_id_with_body_correct_format(client, admin_bearer):
    body = {
        'message': 'hello3',
        'event_id': 100,
        'phone_numbers': ['+639000000001', '09000000002', '0900 000 0003', '0900-000-0004']
    }

    resp = client.post('/message/send', headers=admin_bearer, json=body)
    assert resp.status_code == status.HTTP_409_CONFLICT


def test_201_send_message_admin_new_event_id_with_body_correct_format(client, admin_bearer):
    body = {
        'message': 'hello4',
        'event_id': 200,
        'phone_numbers': ['+639000000001', '09000000002', '0900 000 0003', '0900-000-0004']
    }

    resp = client.post('/message/send', headers=admin_bearer, json=body)
    assert resp.status_code == status.HTTP_201_CREATED


def test_409_send_message_admin_new_event_id_duplicate_numbers(client, admin_bearer):
    body = {
        'message': 'hello5',
        'event_id': 100,
        'phone_numbers': ['+639000000001', '09000000001', '0900 000 0001', '0900-000-0001']
    }

    resp = client.post('/message/send', headers=admin_bearer, json=body)
    assert resp.status_code == status.HTTP_409_CONFLICT


def test_200_get_message_all_id_admin_no_content(client, admin_bearer):
    resp = client.get('/message/status/9999/all', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK


def test_200_get_message_all_id_admin_with_content_not_acknowledged(client, admin_bearer):
    resp = client.get('/message/status/100/all', headers=admin_bearer)

    expected = {
        'sent': [],
        'unsent': ['9000000001', '9000000002', '9000000003', '9000000004'],
        'message': 'hello2',
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_406_get_message_specific_phone_existing_event_id_invalid_phone_num_not_ack(client, admin_bearer):
    resp = client.get('/message/status/100/invalid number', headers=admin_bearer)

    assert resp.status_code == status.HTTP_406_NOT_ACCEPTABLE


def test_200_get_message_specific_phone_existing_event_id_valid_phone_num1_not_ack(client, admin_bearer):
    resp = client.get('/message/status/100/09000000001', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000001'
    assert resp.json()['status'] is False


def test_200_get_message_specific_phone_existing_event_id_valid_phone_num2_not_ack(client, admin_bearer):
    resp = client.get('/message/status/100/+63900-000-0001', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000001'
    assert resp.json()['status'] is False


def test_200_get_message_specific_phone_existing_event_id_valid_phone_num3_not_ack(client, admin_bearer):
    resp = client.get('/message/status/100/9000000001', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000001'
    assert resp.json()['status'] is False


def test_403_get_oldest_to_send_message_admin(client, admin_bearer):
    resp = client.get('/message/to_send', headers=admin_bearer)

    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_200_get_oldest_to_send_message_user_attempt1_no_ack(client, user_bearer_1):
    resp = client.get('/message/to_send', headers=user_bearer_1)

    expected = {
        'event_id': 100,
        'message': 'hello2',
        'phone_number': '9000000001'
    }
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_get_oldest_to_send_message_user_attempt2_no_ack(client, user_bearer_1):
    test_200_get_oldest_to_send_message_user_attempt1_no_ack(client, user_bearer_1)


def test_403_confirm_sent_attempt_admin(client, admin_bearer):
    resp = client.post('/message/acknowledge', headers=admin_bearer)

    assert resp.status_code == status.HTTP_403_FORBIDDEN


def test_200_confirm_sent_event_id_1_attempt_1(client, user_bearer_1):
    body = {
        'event_id': 100,
        'phone_number': '9000000001',
        'is_success': False
    }

    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)

    assert resp.status_code == status.HTTP_200_OK

    resp_json = MessageAcknowledge(**resp.json())
    assert resp_json.event_id == 100
    assert resp_json.phone_number == '9000000001'
    assert resp_json.is_success == False


def test_409_confirm_sent_event_id_1_attempt_2(client, user_bearer_1):
    body = {
        'event_id': 100,
        'phone_number': '9000000001',
        'is_success': False
    }

    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)

    assert resp.status_code == status.HTTP_409_CONFLICT


def test_200_get_message_all_id_admin_with_content_acknowledged(client, admin_bearer):
    resp = client.get('/message/status/100/all', headers=admin_bearer)

    expected = {
        'sent': [],
        'unsent': ['9000000001', '9000000002', '9000000003', '9000000004'],
        'message': 'hello2',
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_get_message_specific_event_id_1_valid_phone_num1_ack(client, admin_bearer):
    resp = client.get('/message/status/100/09000000001', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000001'
    assert resp.json()['status'] is False


def test_200_get_message_specific_event_id_1_valid_phone_num2_not_ack(client, admin_bearer):
    resp = client.get('/message/status/100/09000000002', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000002'
    assert resp.json()['status'] is False


def test_200_get_message_specific_event_id_1_valid_phone_num3_ack(client, admin_bearer):
    resp = client.get('/message/status/100/09000000003', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000003'
    assert resp.json()['status'] is False


def test_200_get_message_specific_event_id_1_valid_phone_num4_ack(client, admin_bearer):
    resp = client.get('/message/status/100/09000000004', headers=admin_bearer)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()['phone_number'] == '9000000004'
    assert resp.json()['status'] is False


def test_200_get_oldest_to_send_message_user_attempt_ack(client, user_bearer_1):
    resp = client.get('/message/to_send', headers=user_bearer_1)

    expected = {
        'event_id': 100,
        'message': 'hello2',
        'phone_number': '9000000002'
    }
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_get_oldest_to_send_message_new_user(client, db_session, user_bearer_2):
    resp = client.get('/message/to_send', headers=user_bearer_2)

    expected = {
        'event_id': 100,
        'message': 'hello2',
        'phone_number': '9000000003'
    }
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_consume_message_event_id_100(client, db_session, user_bearer_1, user_bearer_2):
    body = {
        'event_id': 100,
        'phone_number': '9000000002',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_200_OK

    body = {
        'event_id': 100,
        'phone_number': '9000000003',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_403_FORBIDDEN

    body = {
        'event_id': 100,
        'phone_number': '9000000003',
        'is_success': False
    }
    client.get('/message/to_send', headers=user_bearer_2)
    resp = client.post('/message/acknowledge', headers=user_bearer_2, json=body)
    assert resp.status_code == status.HTTP_200_OK

    body = {
        'event_id': 100,
        'phone_number': '9000000004',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_200_OK


def test_consume_message_event_id_200(client, db_session, user_bearer_1, user_bearer_2):
    body = {
        'event_id': 200,
        'phone_number': '9000000001',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_200_OK

    body = {
        'event_id': 200,
        'phone_number': '9000000002',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_200_OK

    body = {
        'event_id': 200,
        'phone_number': '9000000003',
        'is_success': False
    }
    client.get('/message/to_send', headers=user_bearer_1)
    resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
    assert resp.status_code == status.HTTP_200_OK

    body = {
        'event_id': 200,
        'phone_number': '9000000004',
        'is_success': True
    }
    client.get('/message/to_send', headers=user_bearer_2)
    resp = client.post('/message/acknowledge', headers=user_bearer_2, json=body)
    assert resp.status_code == status.HTTP_200_OK


def test_200_get_message_event_id_100_admin_with_content_all_acknowledged(client, admin_bearer):
    resp = client.get('/message/status/100/all', headers=admin_bearer)

    expected = {
        'sent': ['9000000002', '9000000004'],
        'unsent': ['9000000001', '9000000003'],
        'message': 'hello2',
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_get_message_event_id_200_admin_with_content_all_acknowledged(client, admin_bearer):
    resp = client.get('/message/status/200/all', headers=admin_bearer)

    expected = {
        'sent': ['9000000001', '9000000002', '9000000004'],
        'unsent': ['9000000003'],
        'message': 'hello4',
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_resend_exisiting_event_id_200(client, db_session, admin_bearer, user_bearer_1, user_bearer_2):
    resp = client.post('/message/resend/200/all', headers=admin_bearer)

    expected = {
        'message': 'hello4',
        'sent': [],
        'unsent': ['9000000001', '9000000002', '9000000003', '9000000004']
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected

    for i in range(1, 5):
        body = {
            'event_id': 200,
            'phone_number': f'900000000{i}',
            'is_success': True
        }
        client.get('/message/to_send', headers=user_bearer_1)
        resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
        assert resp.status_code == status.HTTP_200_OK


def test_200_resend_missing_event_id_9999999(client, admin_bearer):
    resp = client.post('/message/resend/9999999/all', headers=admin_bearer)

    expected = {
        'message': '',
        'sent': [],
        'unsent': []
    }

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected


def test_200_resend_with_list_exisiting_event_id_200(client, db_session, admin_bearer, user_bearer_1, user_bearer_2):
    body = {
        'event_id': 100,
        'phone_numbers': ['9000000001', '9000000003']
    }
    expected = {
        'message': 'hello2',
        'sent': ['9000000002', '9000000004'],
        'unsent': ['9000000001', '9000000003']
    }

    resp = client.post('/message/resend', headers=admin_bearer, json=body)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected

    resp = client.get('/message/status/100/all', headers=admin_bearer)

    assert resp.json()['unsent'] == ['9000000001', '9000000003']
    assert resp.json()['sent'] == ['9000000002', '9000000004']

    body = {
        'event_id': 100,
        'phone_numbers': ['9000000002', '9000000004']
    }
    expected = {
        'message': 'hello2',
        'sent': [],
        'unsent': ['9000000001', '9000000002', '9000000003', '9000000004']
    }

    resp = client.post('/message/resend', headers=admin_bearer, json=body)

    assert resp.status_code == status.HTTP_200_OK
    assert resp.json() == expected

    resp = client.get('/message/status/100/all', headers=admin_bearer)

    assert resp.json()['unsent'] == ['9000000001', '9000000002', '9000000003', '9000000004']
    assert resp.json()['sent'] == []

    for i in range(1, 5):
        body = {
            'event_id': 100,
            'phone_number': f'900000000{i}',
            'is_success': True
        }
        client.get('/message/to_send', headers=user_bearer_1)
        resp = client.post('/message/acknowledge', headers=user_bearer_1, json=body)
        assert resp.status_code == status.HTTP_200_OK
