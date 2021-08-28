from src.api.dependencies.get_hasher import hasher

USER_SEEDS = [
    {
        'username': 'admin',
        'password': '123456'
    },
    {
        'username': 'user',
        'password': '123456'
    }
]

for user in USER_SEEDS:
    user['password'] = hasher.hash(user['password'])
