"""Файл для констант, которые используются для тестов."""

BASE_URL = 'http://localhost'

EXCLUDED_URL = {
    'get': ['/health/'],
}


def default_bucket_policy(bucket: str):
    return {
        'Version': '2012-10-17',
        'Statement': [
            {
                'Effect': 'Allow',
                'Principal': {'AWS': '*'},
                'Action': [
                    's3:GetBucketLocation',
                    's3:ListBucket',
                    's3:ListBucketMultipartUploads',
                ],
                'Resource': f'arn:aws:s3:::{bucket}',
            },
            {
                'Effect': 'Allow',
                'Principal': {'AWS': '*'},
                'Action': [
                    's3:GetObject',
                    's3:PutObject',
                    's3:DeleteObject',
                    's3:ListMultipartUploadParts',
                    's3:AbortMultipartUpload',
                ],
                'Resource': f'arn:aws:s3:::{bucket}/*',
            },
        ],
    }
