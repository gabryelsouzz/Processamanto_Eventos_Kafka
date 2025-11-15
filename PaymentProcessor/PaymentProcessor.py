from quixstreams import Application
import logging
from datetime import datetime

# Configurar logging para debug
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PaymentProcessor:
    def __init__(self):
        self.app = Application(
            broker_address='localhost:9092',
            consumer_group='payment-processor-group',
            auto_offset_reset='earliest',
            consumer_poll_timeout=1.0,
        )

        self.input_topic = self.app.topic('banco-server.public.saldo', value_deserializer='json')
        self.output_topic = self.app.topic('valid-payments', value_serializer='json')

    def setup_processing(self):
        logger.info("Setting process pipeline.")

        source_df = self.app.dataframe(self.input_topic)
        source_df = source_df.apply(lambda df: self.add_processing_timestamp(df))
        source_df = source_df.apply(lambda df: self.diff_amount(df))
        source_df = source_df.filter(lambda df: self.is_valid_payment(df))
        source_df = source_df.apply(lambda df: self.log_valid_payment(df))

        source_df.to_topic(self.output_topic, key=lambda value: str(value.get('account_id', 'unknown')))

        return source_df


    def add_processing_timestamp(self, df):
        df['processed_at'] = datetime.now().isoformat()
        df['timestamp'] = df.get('timestamp', df['processed_at'])
        return df

    def diff_amount(self, df):
        before = df.get('before')
        after = df.get('after')

        logger.info(f"{before}, {after}")

        if before is None and after is not None:
            df['amount'] = after.get('saldo', 0) # Record just created
        elif after is None and before is not None:
            df['amount'] = 0 # Record just deleted
        elif before is not None and after is not None:
            df['amount'] = after.get('saldo', 0) - before.get('saldo', 0)
        else:
            df['amount'] = 0
        return df

    def is_valid_payment(self, df):
        try:
            if not df:
                logger.warning("Empty df received for validation.")
                return False

            required_fields = ['amount', 'timestamp']
            for field in required_fields:
                if field not in df:
                    logger.warning(f"Required field is missing: {field}")
                    return False

            amount = float(df['amount'])
            is_valid = (amount == -3.0)

            if not is_valid:
                logger.info(f"Invalid Payment: ID {df.get('account_id')}, Amount: {amount}")

            return is_valid

        except (ValueError, TypeError) as e:
            logger.error(f"Validation Error: {e}, Valor: {df}")
            return False
        except Exception as e:
            logger.error(f"Unexpected Error: {e}")
            return False

    def log_valid_payment(self, df):
        before = df.get('before') or {}
        account_id = before.get('id_conta', 'unknown')
        logger.info(f"Valid payment: ID {account_id}, Amount: R${df['amount']}")
        return df

    def run(self):
        try:
            logger.info("Initializing Payment Processor...")
            logger.info(f"from payments-entry to valid-payments")

            sdf = self.setup_processing()
            self.app.run(sdf)

        except KeyboardInterrupt:
            logger.info("Interrupted by user.")
        except Exception as e:
            logger.error(f"Fatal Error: {e}")
            raise


if __name__ == "__main__":
    processor = PaymentProcessor()
    processor.run()