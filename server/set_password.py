"""Set someone's password - e.g. change the demo staff passwords (which are
published in the README) before the site can be reached from the internet.

    server/.venv/bin/python server/set_password.py EMP-0001

Asks for the new password without showing it. Uses the DB_* settings from
server/.env (or from environment variables, e.g. for the hosted database).
"""
import getpass
import sys

import pymysql
from werkzeug.security import generate_password_hash

import config

MIN_LENGTH = 8


def main():
    if len(sys.argv) != 2:
        sys.exit('Usage: set_password.py <university ID>, e.g. set_password.py EMP-0001')
    university_id = sys.argv[1]
    connection = pymysql.connect(**config.DB, autocommit=True)
    with connection.cursor() as cursor:
        cursor.execute('SELECT full_name, role FROM Users WHERE university_id = %s', (university_id,))
        user = cursor.fetchone()
        if not user:
            sys.exit(f'No account with ID {university_id}')
        print(f'Setting a new password for {user[0]} ({user[1]})')
        password = getpass.getpass('New password: ')
        if len(password) < MIN_LENGTH:
            sys.exit(f'Use at least {MIN_LENGTH} characters')
        if getpass.getpass('Type it again: ') != password:
            sys.exit('The passwords do not match - nothing was changed')
        cursor.execute('UPDATE Users SET password_hash = %s WHERE university_id = %s',
                       (generate_password_hash(password), university_id))
    connection.close()
    print('Password changed.')


if __name__ == '__main__':
    main()
