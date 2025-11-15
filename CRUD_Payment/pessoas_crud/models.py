from django.db.models import Model, CharField

class Pessoa(Model):

    id_pessoa   : CharField = CharField(max_length=8, primary_key=True, null=False)
    nome        : CharField = CharField(max_length=100, null=False)

    class Meta:
        db_table = 'pessoas'
        managed = False

    def get_nome(self):
        return self.nome

    def get_id_pessoa(self):
        return self.id_pessoa

    def to_json(self):
        return {
            'id_pessoa': self.id_pessoa,
            'nome': self.nome
        }

    def __str__(self):
        return f'{self.nome} ({self.id_pessoa})'