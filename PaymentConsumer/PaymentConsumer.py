from confluent_kafka import Consumer, KafkaError, Message
import logging
import socket
import json
import psycopg2
from psycopg2.extensions import connection as psy_connection
from datetime import datetime as dt


logging.basicConfig( level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class PaymentConsumer:

    """A Kafka consumer that processes valid payment messages and stores them in a TimeScaleDB database."""

    def __init__(self, bootstrap_servers, group_id, db_conn_string) -> None:

        """
        :param bootstrap_servers: server address for Kafka
        :param group_id: group identifier for the Kafka consumer
        :param db_conn_string: connection string for the TimeScaleDB database
        """

        self.config: dict = {
            'bootstrap.servers': bootstrap_servers,
            'group.id': group_id,
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': False,
            'client.id': socket.gethostname(),
            'broker.address.family': 'v4',
        }

        self.consumer: Consumer = Consumer(self.config)
        self.topic: str = 'valid-payments'
        self.db_conn_string: str = db_conn_string
        self.db_conn: psy_connection|None = None


    def connect_db(self) -> None:

        """Establishes a connection to the TimeScaleDB database."""

        try:
            self.db_conn: psy_connection = psycopg2.connect(self.db_conn_string)
            logger.info("Connected to the database successfully.")
        except Exception as e:
            logger.error("Failed to connect to the database: %s", e)
            raise


    def process_message(self, message) -> bool:

        """
        Processes a single Kafka message and inserts it into the database.
        :arg: message: The Kafka message to process.
        :return: True if the message was processed successfully, False otherwise.
        """

        try:
            account_id = message['before']['id_conta']
            amount = message['amount']
            processed_at = message['processed_at']
            before_balance = message['before']['saldo']
            after_balance = message['after']['saldo']
            kafka_ts_ms = dt.fromisoformat(message['ts_ms'].replace('Z', ''))

            with self.db_conn.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO valid_payments (account_id, amount, processed_at, before_balance, after_balance, kafka_ts_ms)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (account_id, amount, processed_at, before_balance, after_balance, kafka_ts_ms)
                )
                self.db_conn.commit()
                logger.info("Inserted payment record for account_id: %s", account_id)
                return True

        except Exception as e:
            logger.error("Failed to process message: %s", e)
            self.db_conn.rollback()
            return False


    def consume_message(self) -> None:

        """Starts consuming messages from the Kafka topic and processes them."""

        self.connect_db()
        logger.info('Starting to consume messages from topic: %s', self.topic)

        self.consumer.subscribe([self.topic])
        logger.info('Waiting for messages from the topic %s', self.topic)

        try:
            while True:
                message: Message = self.consumer.poll(1.0)

                if message is None: continue
                if message.error():
                    if message.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.error("Failed to consume message: %s", message.error())
                        break

                message_value: dict = json.loads(message.value().decode('utf-8'))
                logger.info('Received message: %s', message_value)

                if self.process_message(message_value):
                    self.consumer.commit(message=message, asynchronous=False)

        except KeyboardInterrupt:
            print('\nConsumption interrupted by user')

        except Exception as e:
            logger.error("An error occurred: %s", e)

        finally:
            self.consumer.close()
            if self.db_conn:
                self.db_conn.close()
            logger.info('Consumer closed and database connection terminated.')



if __name__ == '__main__':
    bootstrap_servers: str = 'localhost:9092'
    group_id: str = 'payment-db-sink-group'
    db_conn_string: str = \
        'dbname=payments_db user=ts_user password=ts_password host=localhost port=5433'

    consumer: PaymentConsumer = PaymentConsumer(bootstrap_servers, group_id, db_conn_string)
    consumer.consume_message()

