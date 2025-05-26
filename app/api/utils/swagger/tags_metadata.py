def get_tags_metadata() -> list[dict]:
    """Генерируем доку для тегов.

    Returns:
        list[dict]
    """

    return [
        # Client
        {
            'name': 'Files',
            'description': 'Клиентские ручки',
        },
        {
            'name': 'Files|Enum',
            'description': 'Ручки для получения enum',
            'parent': 'Client',
        },
        {
            'name': 'Files|File',
            'description': 'Ручки для работы с файлами',
            'parent': 'Client',
        },
    ]
