class Config:
    SECRET_KEY = 'K3y5xFramw0rk'
    DEBUG      = True

class DevelopmentConfig(Config):
    MYSQL_HOST     = 'localhost'
    MYSQL_USER     = 'root'
    MYSQL_PASSWORD = 'mysql'
    MYSQL_DB       = 'cesetek'
    MAIL_SERVER    = 'smtp.gmail.com'
    MAIL_PORT      = 587
    MAIL_USE_TLS   = True
    MAIL_DEBUG     = False
    MAIL_USERNAME  = 'omar.rodriguez3528@alumnos.udg.mx'
    MAIL_PASSWORD  = 'zycmgaxvdqexqnle'
    MAIL_DEFAULT_SENDER = ('CesetekApp', 'omar.rodriguez3528@alumnos.udg.mx')

config = {
    'development': DevelopmentConfig
}