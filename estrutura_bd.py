from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# Criar uma API Flask
app = Flask(__name__)

# Criar uma instância de SQLAlchemy
app.config['SECRET_KEY'] = 'TEST123456'
# db_path = 'C:\\Users\\cristiano\\Desktop\\Curso Pythonista Autodidata\\Módulo 9\\aula 17\\db_blog.db'
# app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres.kmacvqltolhotnlocwee:QoBccDpDlk1dCLQq@aws-0-us-west-2.pooler.supabase.com:6543/postgres'

db = SQLAlchemy(app)
db:SQLAlchemy

# Definir a estrutura da tabela Postagem
    # Colunas: (id_postagem, titulo, autor)
class cls_Postagem(db.Model):
    __tablename__ = 'tbl_postagem'
    id_postagem = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String)
    id_autor = db.Column(db.Integer, db.ForeignKey('tbl_autor.id_autor'))


# Definir a estrutura da tabela Autor
    # Colunas: (id_autor, nome, email, senha, admin, postagens)
class cls_autor(db.Model):
    __tablename__ = 'tbl_autor'
    id_autor = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String)
    email = db.Column(db.String)
    senha = db.Column(db.String)
    admin = db.Column(db.Boolean)
    postagens = db.relationship('cls_Postagem')


# Executar o comando para criar o banco de dados
def inicializar_bd():
    with app.app_context():
        db.drop_all()
        db.create_all()

        # Criar usuários administradores
        autor = cls_autor(nome='cristiano', email='cristiano@email.com.br', senha='123456', admin=True)

        db.session.add(autor)
        db.session.commit()


if __name__ == '__main__':
    inicializar_bd()
