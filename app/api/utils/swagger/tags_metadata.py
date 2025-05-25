def get_tags_metadata() -> list[dict]:
    """Генерируем доку для тегов.

    Returns:
        list[dict]
    """

    return [
        # Client
        {
            'name': 'Client',
            'description': 'Клиентские ручки',
        },
        {
            'name': 'Client|Enum',
            'description': 'Ручки для получения enum',
            'parent': 'Client',
        },
        {
            'name': 'Client|User Device',
            'description': 'Ручки для работы с устройствами пользователей',
            'parent': 'Client',
        },
        {
            'name': 'Client|User',
            'description': 'Ручки для работы с объектом пользователя',
            'parent': 'Client',
        },
        {
            'name': 'Client|Friendship',
            'description': 'Ручки для работы c дружескими связями',
            'parent': 'Client',
        },
    ]
