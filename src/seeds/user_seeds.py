from src.api.dependencies.get_hasher import hasher

USER_SEEDS = [
    {
        'username': 'admin',
        'password': hasher.hash('123456'),
        'role_id': 1
    },
    {
        'username': 'user1',
        'password': hasher.hash('123456'),
        'role_id': 2
    },
    {
        'username': 'user2',
        'password': hasher.hash('123456'),
        'role_id': 2
    },
    {
        'username': 'user3',
        'password': hasher.hash('123456'),
        'role_id': 2
    }
]
