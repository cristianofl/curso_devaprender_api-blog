from flask import Flask, jsonify, request, make_response
from estrutura_bd import cls_Postagem, cls_autor, app, db
import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps

def token_obrigatorio(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # Verificar se um token foi enviado com a solicitação
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']
        if not token:
            return jsonify({'mensagem' : 'Token não foi incluído!'}, 401)
        # Se temos um token, validar acesso consultando o BD
        try:
            resultado = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
            autor = cls_autor.query.filter_by(id_autor =resultado['id_autor']).first()
        except:
            return jsonify({'mensagem' : 'Token é inválido!'}), 401
        return f(autor, *args, **kwargs)
    return decorated


@app.route('/login')
def login():
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return make_response('Login inválido', 401, {'WWW-Authenticate' : 'Basic realm="Login Obrigatório"'})
    usuario = cls_autor.query.filter_by(nome=auth.username).first()
    if not usuario:
        return make_response('Login inválido', 401, {'WWW-Authenticate' : 'Basic realm="Login Obrigatório"'})
    if auth.password == usuario.senha:
        token = jwt.encode({'id_autor':usuario.id_autor, 'exp': datetime.now(timezone.utc) + timedelta(minutes=30)}, app.config['SECRET_KEY'])
        return jsonify({'token':token})
    return make_response('Login inválido', 401, {'WWW-Authenticate' : 'Basic realm="Login Obrigatório"'})

    
### API PARA INTERAGIR NA TABELA DE POSTAGENS! ###

# GET - para retornar as postagens (http://localhost:5000/postagem)
@app.route('/postagem')
@token_obrigatorio
def obter_postagens(autor):
    postagem = cls_Postagem.query.all()
    lista_postagens = []
    for post in postagem:
        post_atual = {}
        post_atual['titulo'] = post.titulo
        post_atual['id_autor'] = post.id_autor
        lista_postagens.append(post_atual)
    
    return jsonify({'postagem' : lista_postagens})


# GET com ID - para buscar postagens específicas por meio do id (http://localhost:5000/postagem/[id_postagem])
@app.route('/postagem/<int:indice>', methods=['GET'])
@token_obrigatorio
def obter_postagem_por_id(autor, id_postagem):
    postagem = cls_Postagem.query.filter_by(id_postagem=id_postagem).first()
    post_atual = {}    
    try:
        post_atual['titulo'] = postagem.titulo
    except:
        pass
    post_atual['id_autor'] = postagem.id_autor

    # return jsonify(f'Você buscou pela postagem: {post_atual}')
    # Realizando return no formato JSON
    return jsonify({'postagens' : post_atual})


# POST - Criar uma nova postagem (http://localhost:5000/postagem)
@app.route('/postagem', methods=['POST'])
@token_obrigatorio
def nova_postagem(autor):
    nova_postagem = request.get_json()
    postagem = cls_Postagem(titulo=nova_postagem['titulo'], id_autor=nova_postagem['id_autor'])

    db.session.add(postagem)
    db.session.commit

    return jsonify({'mensagem' : 'Post criado com sucesso!'}), 200


# PUT - Alterando uma postagem existente (http://localhost:5000/postagem[id_postagem])
@app.route('/postagem/<int:indice>', methods=['PUT'])
@token_obrigatorio
def alterar_postagem(autor, id_postagem):
    postagem_alterada = request.get_json()
    postagem = cls_Postagem.query.filter_by(id_postagem=id_postagem).first()
    try:
        postagem.titulo = postagem_alterada['titulo']
    except:
        pass
    try:
        postagem.id_autor = postagem_alterada['id_autor']
    except:
        pass

    db.session.commit()
    return jsonify({'mensagem' : 'Post alterado com sucesso!'}), 200


# DELETE - Excluindo uma postagem (http://localhost:5000/postagem/[id_postagem])
@app.route('/postagem/<int:indice>', methods=['DELETE'])
@token_obrigatorio
def excluir_postagem(autor, id_postagem):
    postagem_excluir = cls_Postagem.query.filter_by(id_postagem=id_postagem).first()
    if postagem_excluir is not None:
        db.session.delete(postagem_excluir)
        db.session.commit()
        return jsonify({'mensagem' : 'Postagem exluída com sucesso!'}), 200
    else:
        return jsonify({'mensagem' : 'Não fora encontrado postagem com esse id!'}), 404


### API PARA INTERAGIR NA TABELA DE AUTORES! ###

# GET - para retornar os autores (http://localhost:5000/autores)
@app.route('/autores')
@token_obrigatorio
def obter_autores(autor):
    autores = cls_autor.query.all()
    lista_autores = []
    for autor in autores:
        autor_atual = {}
        autor_atual['id_autor'] = autor.id_autor
        autor_atual['nome'] = autor.nome
        autor_atual['email'] = autor.email
        lista_autores.append(autor_atual)

    return jsonify({'autores': lista_autores})


# GET com ID - para buscar autores específicos por meio do id (http://localhost:5000/postagem/[id_autor])
@app.route('/autores/<int:id_autor>', methods=['GET'])
@token_obrigatorio
def obter_autor_por_id(autor, id_autor):
    autor = cls_autor.query.filter_by(id_autor=id_autor).first()
    if not autor:
        return jsonify(f'Autor não encontrado!')
    autor_atual = {}
    autor_atual['id_autor'] = autor.id_autor
    autor_atual['nome'] = autor.nome
    autor_atual['email'] = autor.email

    # return jsonify(f'Você buscou pelo autor: {autor_atual}')
    # Realizando return no formato JSON
    return jsonify({'autor': autor_atual})


# POST - para incluir autores
@app.route('/autores', methods=['POST'])
@token_obrigatorio
def novo_autor(autor):
    novo_autor = request.get_json()
    autor = cls_autor(nome=novo_autor['nome'], senha=novo_autor['senha'], email=novo_autor['email'])

    db.session.add(autor)
    db.session.commit()

    return jsonify({'mensagem' : 'Usuário criado com sucesso!'}), 200


# PUT - para editar um autor
@app.route('/autores/<int:id_autor>', methods=['PUT'])
@token_obrigatorio
def alterar_autor(autor, id_autor):
    usuario_alterar = request.get_json()
    autor = cls_autor.query.filter_by(id_autor=id_autor).first()
    if not autor:
        return jsonify({'mensagem' : 'Este usuário não fora encontrado!'})
    try:
        autor.nome = usuario_alterar['nome']
    except:
        pass
    try:
        autor.email = usuario_alterar['email']
    except:
        pass
    try:
        autor.senha = usuario_alterar['senha']
    except:
        pass
    
    db.session.commit()
    return jsonify({'mensagem' : 'Usuário alterado com sucesso!'})


# DELETE - Excluir um autor
@app.route('/autores/<int:id_autor>', methods=['DELETE'])
@token_obrigatorio
def excluir_autor(autor, id_autor):
    autor_existe = cls_autor.query.filter_by(id_autor=id_autor).first()
    if autor_existe is not None:
        db.session.delete(autor_existe)
        db.session.commit()
        return jsonify({'mensagem' : 'Autor excluído com sucesso!'})
    else:
        return jsonify({'mensagem' : 'Este autor não fora encontrado!'})


app.run(port=5000, host= 'localhost', debug=True)
