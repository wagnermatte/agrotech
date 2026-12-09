# Sistema de Gestão de Máquinas Agrícolas

Projeto de Linguagem de Programação I para cadastrar máquinas, analisar registros de operação agricola e gerar relatórios no terminal.

**Integrantes:** Wagner Matheus Tomé Oliveira.

## Como executar

É necessário Python3. Não é necessário instalar bibliotecas adicionais. Baixe e extraia a pasta do projeto; no terminal, entre nela e execute:

```bash
python3 sistema.py
```

## Funcionalidades

- Cadastrar, listar, consultar por código ou parte do nome, alterar e excluir máquinas.
- Analisar horas trabalhadas, consumo de combustível e área trabalhada, por dia ou período inclusivo. Para cada máquina, mostra total, média por registro, mínimo e máximo.
- Criar, consultar e excluir relatórios pelo item 6 do menu. Cada relatório com dados é salvo automaticamente em um arquivo JSON individual. Ao selecionar um período, o sistema exibe a primeira e a última data do CSV.
- Validar campos, anos, datas e números; informar erros de leitura e permitir novas operações pelo menu.

## Arquivos

- `sistema.py`: funções, menus, leitura, escrita e análise.
- `maquinas.json`: cadastro persistente, acompanhado de três exemplos fictícios.
- `metricas.csv`: dados de exemplo. Cada linha representa uma medição de uma máquina em um dia; os dados são fictícios. As datas usam `AAAA-MM-DD`, enquanto a entrada no terminal usa `DD/MM/AAAA`.
- `relatorios/`: criada ao salvar o primeiro relatório. Cada JSON guarda data de criação, filtro, estatísticas, resultado e registros usados, preservando o histórico mesmo que o CSV ou o cadastro mude. Sem dados no período, nenhum relatório é salvo. Arquivos JSON da antiga pasta `analises/` e relatórios TXT antigos continuam acessíveis pelo mesmo menu se forem mantidos na pasta do projeto.

O CSV possui as colunas `data`, `maquina_id`, `horas`, `combustivel` (litros) e `area` (hectares). O código da máquina conecta o cadastro às medições. Máquinas novas não possuem medições até que linhas sejam acrescentadas ao CSV manualmente. A exclusão de uma máquina preserva suas medições históricas; elas aparecem como máquina não cadastrada ou excluída. Códigos usados no histórico não são reutilizados. Não exclua ou renomeie o CSV, pois ele é necessário inclusive para reservar códigos ao cadastrar.
