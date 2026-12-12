from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "mysql+pymysql://3jNww68w4bPZdDW.root:IV7OphW7To2UBq3l@gateway01.ap-northeast-1.prod.aws.tidbcloud.com:4000/test?ssl_ca=<CA_PATH>&ssl_verify_cert=true&ssl_verify_identity=true"

engine = create_engine(
  DATABASE_URL,
  pool_pre_ping = True,
  connect_args= {
    "ssl":{
      "ssl":True
    }
  }
)

sessionlocal = sessionmaker(bind=engine)
Base = declarative_base()
