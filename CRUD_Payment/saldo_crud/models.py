from django.db.models import Model, OneToOneField, FloatField,DO_NOTHING

class Saldo(Model):

    id_conta: OneToOneField = OneToOneField('contas_crud.Conta', to_field='id_conta', on_delete=DO_NOTHING, primary_key=True, db_column='id_conta')
    saldo   : FloatField = FloatField(null=False, default=0)

    class Meta:
        db_table = 'saldo'
        managed = False

    def get_id_conta(self) -> int:
        return self.id_conta

    def get_saldo(self) -> int:
        return self.saldo

    def to_json(self) -> dict:
        return {
            'id_conta': str(self.id_conta),
            'saldo': self.saldo
        }