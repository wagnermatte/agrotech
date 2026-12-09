"""Gerenciamento de máquinas agrícolas e análise de dados fictícios."""
import csv
import json
import math
import statistics
import uuid
from datetime import datetime
from pathlib import Path

#revisado
PASTA = Path(__file__).resolve().parent
ARQUIVO_MAQUINAS = PASTA / 'maquinas.json'
ARQUIVO_METRICAS = PASTA / 'metricas.csv'
PASTA_RELATORIOS = PASTA / 'relatorios'
PASTA_ANTIGA = PASTA / 'analises'
CAMPOS = ['id', 'nome', 'tipo', 'marca', 'modelo', 'ano']
METRICAS = {'horas': 'Horas trabalhadas (h)', 'combustivel': 'Combustível consumido (L)', 'area': 'Área trabalhada (ha)'}

#revisado
def carregar_maquinas():
    if not ARQUIVO_MAQUINAS.exists():
        return []
    with ARQUIVO_MAQUINAS.open(encoding='utf-8') as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, list) or any(not isinstance(m, dict) or any(c not in m for c in CAMPOS) for m in dados):
        raise ValueError('O arquivo de máquinas está em formato inválido.')
    return dados

#revisado
def salvar_maquinas(maquinas):
    with ARQUIVO_MAQUINAS.open('w', encoding='utf-8') as arquivo:
        json.dump(maquinas, arquivo, ensure_ascii=False, indent=2)

#revisado
def texto(mensagem, padrao=None):
    while True:
        valor = input(mensagem).strip()
        if not valor and padrao is not None:
            return str(padrao)
        if valor:
            return valor
        print('O campo não pode ficar vazio.')

#revisado
def ano_valido(mensagem, padrao=None):
    while True:
        valor = texto(mensagem, padrao)
        try:
            ano = int(valor)
            if 1900 <= ano <= datetime.now().year + 1:
                return ano
        except ValueError:
            pass
        print(f'Informe um ano entre 1900 e {datetime.now().year + 1}.')

#revisado
def mostrar_maquina(m):
    print(f"Código: {m['id']} | Nome: {m['nome']} | Tipo: {m['tipo']} | Marca: {m['marca']} | Modelo: {m['modelo']} | Ano: {m['ano']}")

#revisado
def listar(maquinas):
    if not maquinas:
        print('Nenhuma máquina cadastrada.')
        return
    for maquina in maquinas:
        mostrar_maquina(maquina)

#revisado
def selecionar(maquinas):
    if not maquinas:
        print('Nenhuma máquina cadastrada.')
        return None
    codigo = input('Informe o código da máquina: ').strip()
    for maquina in maquinas:
        if str(maquina['id']) == codigo:
            return maquina
    print('Máquina não encontrada.')
    return None

#revisado
def cadastrar(maquinas):
    print('\nNOVO CADASTRO')
    usados = [int(m['id']) for m in maquinas]
    try:
        usados += [int(r['maquina_id']) for r in ler_metricas()]
    except (FileNotFoundError, ValueError, OSError) as erro:
        print(f'Cadastro interrompido para preservar o vínculo com o histórico: {erro}')
        return
    maquina = {'id': max(usados, default=0) + 1}
    for campo, rotulo in [('nome', 'Nome'), ('tipo', 'Tipo'), ('marca', 'Marca'), ('modelo', 'Modelo')]:
        maquina[campo] = texto(f'{rotulo}: ')
    maquina['ano'] = ano_valido('Ano: ')
    maquinas.append(maquina)
    salvar_maquinas(maquinas)
    print(f"Máquina cadastrada com código {maquina['id']}.")

#revisado
def consultar(maquinas):
    busca = texto('Código ou parte do nome: ').casefold()
    encontrados = [m for m in maquinas if str(m['id']) == busca or busca in m['nome'].casefold()]
    if encontrados:
        listar(encontrados)
    else:
        print('Nenhuma máquina encontrada.')

#revisado
def alterar(maquinas):
    maquina = selecionar(maquinas)
    if maquina is None:
        return
    mostrar_maquina(maquina)
    print('Pressione Enter para manter o valor atual.')
    for campo, rotulo in [('nome', 'Nome'), ('tipo', 'Tipo'), ('marca', 'Marca'), ('modelo', 'Modelo')]:
        maquina[campo] = texto(f"{rotulo} [{maquina[campo]}]: ", maquina[campo])
    maquina['ano'] = ano_valido(f"Ano [{maquina['ano']}]: ", maquina['ano'])
    salvar_maquinas(maquinas)
    print('Máquina alterada.')

#revisado
def excluir(maquinas):
    maquina = selecionar(maquinas)
    if maquina is None:
        return
    mostrar_maquina(maquina)
    print('O histórico de métricas será preservado.')
    if input('Confirma a exclusão? (s/n): ').strip().lower() == 's':
        maquinas.remove(maquina)
        salvar_maquinas(maquinas)
        print('Máquina excluída.')
    else:
        print('Exclusão cancelada.')

#revisado
def ler_metricas():
    registros = []
    with ARQUIVO_METRICAS.open(encoding='utf-8-sig', newline='') as arquivo:
        leitor = csv.DictReader(arquivo)
        colunas = {'data', 'maquina_id', *METRICAS}
        if not leitor.fieldnames or not colunas.issubset(leitor.fieldnames):
            raise ValueError('CSV deve conter: data, maquina_id, horas, combustivel e area.')
        for numero, linha in enumerate(leitor, 2):
            try:
                data = datetime.strptime(linha['data'].strip(), '%Y-%m-%d').date()
                codigo = int(linha['maquina_id'])
                valores = {c: float(linha[c].replace(',', '.')) for c in METRICAS}
                if codigo <= 0 or any(not math.isfinite(v) or v < 0 for v in valores.values()):
                    raise ValueError
                registros.append({'data': data, 'maquina_id': codigo, **valores})
            except (ValueError, TypeError, AttributeError, KeyError):
                raise ValueError(f'Dados inválidos na linha {numero} do CSV.') from None
    return registros

#revisado
def data_usuario(mensagem):
    while True:
        try:
            return datetime.strptime(input(mensagem).strip(), '%d/%m/%Y').date()
        except ValueError:
            print('Data inválida. Use DD/MM/AAAA.')

#revisado
def filtrar(registros):
    if not registros:
        print('Não há dados de métricas no CSV.')
        return [], ''
    inicio_disponivel = min(r['data'] for r in registros)
    fim_disponivel = max(r['data'] for r in registros)
    while True:
        opcao = input('1 - Dia específico | 2 - Período: ').strip()
        if opcao == '1':
            inicio = fim = data_usuario('Informe o dia (DD/MM/AAAA): ')
            descricao = f"Dia: {inicio:%d/%m/%Y}"
            break
        if opcao == '2':
            print(f'Datas disponíveis no CSV: {inicio_disponivel:%d/%m/%Y} a {fim_disponivel:%d/%m/%Y}.')
            inicio = data_usuario('Data inicial (DD/MM/AAAA): ')
            fim = data_usuario('Data final (DD/MM/AAAA): ')
            if inicio > fim:
                print('A data inicial deve ser anterior ou igual à final. Tente novamente.')
                continue
            descricao = f"Período: {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}"
            break
        print('Opção inválida.')
    return [r for r in registros if inicio <= r['data'] <= fim], descricao

#revisado
def gerar_texto(registros, descricao, maquinas):
    nomes = {int(m['id']): m['nome'] for m in maquinas}
    linhas = ['ANÁLISE DE MÁQUINAS AGRÍCOLAS', descricao, f'Registros analisados: {len(registros)}', '']
    for codigo in sorted({r['maquina_id'] for r in registros}):
        dados = [r for r in registros if r['maquina_id'] == codigo]
        nome = nomes.get(codigo, 'Máquina não cadastrada ou excluída')
        linhas.append(f'Máquina {codigo} - {nome} | Registros: {len(dados)}')
        for campo, rotulo in METRICAS.items():
            valores = [r[campo] for r in dados]
            linhas.append(f'  {rotulo}: total: {sum(valores):.2f} | média: {statistics.mean(valores):.2f} | mínimo: {min(valores):.2f} | máximo: {max(valores):.2f}')
        linhas.append('')
    linhas.append('Médias calculadas por registro do CSV; períodos incluem as duas datas.')
    return '\n'.join(linhas)

#revisado
def salvar_relatorio(registros, descricao, maquinas, resultado):
    nomes = {int(m['id']): m['nome'] for m in maquinas}
    maquinas_analisadas = []
    for codigo in sorted({r['maquina_id'] for r in registros}):
        dados = [r for r in registros if r['maquina_id'] == codigo]
        estatisticas = {}
        for campo in METRICAS:
            valores = [r[campo] for r in dados]
            estatisticas[campo] = {
                'total': sum(valores), 'media': statistics.mean(valores),
                'minimo': min(valores), 'maximo': max(valores)
            }
        maquinas_analisadas.append({
            'codigo': codigo,
            'nome': nomes.get(codigo, 'Máquina não cadastrada ou excluída'),
            'quantidade_registros': len(dados), 'estatisticas': estatisticas
        })
    agora = datetime.now()
    relatorio = {
        'criada_em': agora.isoformat(timespec='seconds'),
        'filtro': descricao,
        'quantidade_registros': len(registros),
        'maquinas': maquinas_analisadas,
        'resultado_formatado': resultado,
        'registros': [{**r, 'data': r['data'].isoformat()} for r in registros]
    }
    PASTA_RELATORIOS.mkdir(exist_ok=True)
    nome = f"relatorio_{agora:%Y%m%d_%H%M%S_%f}_{uuid.uuid4().hex[:8]}.json"
    caminho = PASTA_RELATORIOS / nome
    with caminho.open('x', encoding='utf-8') as arquivo:
        json.dump(relatorio, arquivo, ensure_ascii=False, indent=2)
    print(f'Relatório salvo em relatorios/{nome}.')

#revisado
def criar_relatorio(maquinas):
    registros = ler_metricas()
    filtrados, descricao = filtrar(registros)
    if not filtrados:
        print('Nenhum registro encontrado para a seleção; nenhum relatório foi salvo.')
        return
    resultado = gerar_texto(filtrados, descricao, maquinas)
    print('\n' + resultado)
    salvar_relatorio(filtrados, descricao, maquinas, resultado)

#revisado
def escolher_relatorio():
    arquivos = sorted(PASTA_RELATORIOS.glob('*.json'), reverse=True)
    arquivos += sorted(PASTA_RELATORIOS.glob('*.txt'), reverse=True)
    arquivos += sorted(PASTA_ANTIGA.glob('*.json'), reverse=True)
    if not arquivos:
        print('Nenhum relatório salvo.')
        return None
    for indice, caminho in enumerate(arquivos, 1):
        descricao = caminho.name
        if caminho.suffix == '.json':
            try:
                with caminho.open(encoding='utf-8') as arquivo:
                    dados = json.load(arquivo)
                descricao += f" | {dados.get('criada_em', 'Data desconhecida')} | {dados.get('filtro', 'Filtro desconhecido')}"
            except (OSError, ValueError, UnicodeError, AttributeError):
                descricao += ' | Arquivo inválido ou inacessível'
        if caminho.parent == PASTA_ANTIGA or caminho.suffix == '.txt':
            descricao += ' | versão anterior'
        print(f'{indice} - {descricao}')
    try:
        indice = int(input('Número do relatório: '))
        if 1 <= indice <= len(arquivos):
            return arquivos[indice - 1]
    except ValueError:
        pass
    print('Número inválido.')
    return None

#revisado
def visualizar_relatorio(caminho):
    if caminho.suffix == '.txt':
        print('\n' + caminho.read_text(encoding='utf-8'))
        return
    with caminho.open(encoding='utf-8') as arquivo:
        dados = json.load(arquivo)
    if not isinstance(dados, dict) or not isinstance(dados.get('resultado_formatado'), str):
        print('Arquivo de relatório inválido.')
        return
    print(f"\nCriado em: {dados.get('criada_em', 'Não informado')}\n{dados['resultado_formatado']}")

#revisado
def menu_relatorios(maquinas):
    while True:
        print(
            '\nRELATÓRIOS\n'
            '1 - Criar e salvar\n'
            '2 - Listar e consultar\n'
            '3 - Excluir\n'
            '0 - Voltar'
            )
        opcao = input('Escolha: ').strip()
        if opcao == '0':
            return
        if opcao == '1':
            criar_relatorio(maquinas)
        elif opcao in ('2', '3'):
            caminho = escolher_relatorio()
            if caminho and opcao == '2':
                visualizar_relatorio(caminho)
            elif caminho and input(f'Excluir {caminho.name}? (s/n): ').strip().lower() == 's':
                caminho.unlink()
                print('Relatório excluído.')
        else:
            print('Opção inválida.')

#revisado
def main():
    while True:
        print('\n=== AGROTECH | GESTÃO DE MÁQUINAS AGRÍCOLAS ===')
        print(
            '1 - Cadastrar máquina\n'
            '2 - Listar máquinas\n'
            '3 - Consultar máquina\n'
            '4 - Alterar máquina\n'
            '5 - Excluir máquina\n'
            '6 - Relatórios\n'
            '0 - Sair'
            )
        try:
            opcao = input('Escolha: ').strip()
            if opcao == '0':
                print('Até logo!')
                break
            maquinas = carregar_maquinas()
            if opcao == '1': cadastrar(maquinas)
            elif opcao == '2': listar(maquinas)
            elif opcao == '3': consultar(maquinas)
            elif opcao == '4': alterar(maquinas)
            elif opcao == '5': excluir(maquinas)
            elif opcao == '6': menu_relatorios(maquinas)
            else: print('Opção inválida.')
        except (OSError, ValueError, json.JSONDecodeError, UnicodeError) as erro:
            print(f'Não foi possível concluir a operação: {erro}')
        except (KeyboardInterrupt, EOFError):
            print('\nSistema encerrado.')
            break


if __name__ == '__main__':
    main()
