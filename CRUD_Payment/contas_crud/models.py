from django.db.models import Model, AutoField, ForeignKey, DO_NOTHING

class Conta(Model):

    id_conta : AutoField  = AutoField(primary_key=True)
    id_pessoa: ForeignKey = ForeignKey(
        'pessoas_crud.Pessoa',
            to_field='id_pessoa',
            db_column='id_pessoa',
            max_length=8,
            on_delete=DO_NOTHING
    )

    class Meta:
        db_table = 'contas'
        managed = False

    def get_id_conta(self) -> int:
        return self.id_conta

    def get_id_pessoa(self) -> int:
        return self.id_pessoa

    def to_json(self) -> dict:
        return {
            'id_pessoa': str(self.id_pessoa),
            'id_conta': self.id_conta
        }