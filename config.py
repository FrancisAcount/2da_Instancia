class Config:
    SECRET_KEY = 'clave_secreta'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:@localhost/biblioteca'
    SQLALCHEMY_TRACK_MODIFICATIONS = False