---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-textos-contam-cartoes
commit: 19033834fe5ccdb94b47001b9d922c3e6d6c7842
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1194, PR 2020 (textos contam cartões)

Lido: o diff inteiro de `6cfa03ff01fefebadf907e0fa4762364c83f52ce` a `19033834fe5ccdb94b47001b9d922c3e6d6c7842` (12 arquivos: texto, teste e spec de mutação; nada em `bin/`, `hooks/`, `docs/regras/` ou `.github/`).

- ci: 19033834fe5ccdb94b47001b9d922c3e6d6c7842 verde

Fora do verde ficam só `bateria`, que espera o parecer, e `catraca`, que espera o rótulo do dono; a conferência da catraca passou.

Gatilhos: controles do Forge (`tests/config.json`)

afrouxamento real: não. A regra é a mesma (a versão só fecha com 20, sem versão por dia); muda o nome da unidade, por ordem do dono de 30/12, para a que o contador e o corte já usam desde o PR 2012.

## Achados

## Sondas

## Detalhe dos achados
Nenhum achado. O que foi conferido:

- **Invariantes (`tests/config.json:202`, `:641`, `:642`, `:682`).** Comparação dos dois lados do JSON, item a item: 1472 entradas antes e 1472 depois. Saem 4 invariantes e entram 4, nos mesmos 3 arquivos, com o mesmo número e a mesma exigência. Nenhum invariante de outra regra saiu ou mudou.
- **Motivos (`tests/config.json:901`, `:944`).** As 2 chaves são iguais, letra a letra, aos invariantes novos; `regra` segue `R-FLUXO` nas duas.
- **O invariante novo prende o texto.** Cada um dos 4 casa com o arquivo que protege no head: apagar o trecho ainda reprova.
- **Fixture (`tests/fixtures/diretrizes-do-dono.json:137`, `:139`, `:219`, `:223`).** 247 entradas antes e depois; só as diretrizes 21 e 34 mudam (um resumo e um trecho em cada), e nenhuma perde trecho.
- **Corte no `agents/tech-lead.md:44`.** "marcadas quando ela soma 20 itens" vira "marcadas com 20 cartões entregues". A condição, o "sem versão por dia", o PR único para a `main` e o merge só do usuário (`R-MAIN`) seguem na mesma linha.
- **Texto e ferramenta concordam.** `bin/forge-fechar:2610` chama o contador com o quadro, e `bin/forge-contador:205` conta os cartões em Pronto depois da marca. O texto novo descreve o corte que já existe e não abre caminho novo para a versão sair.
- **Conteúdo público.** O diff não traz segredo, dado pessoal nem endereço externo.

Teste do diff, rodado nesta cópia: `tests/test_contador_conta_cartoes.py`, 16 testes, todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação estrutural dos dois JSON, `gh pr checks` e o teste acima. Nenhuma varredura de segredo ou de dependência foi rodada à parte: o diff não toca dependência, workflow nem configuração com credencial.
