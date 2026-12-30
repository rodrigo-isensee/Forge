---
tipo: review
contrato: 1
pedido: release-0.51.3
branch: melhoria/release-0.51.3
commit: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: leva da 0.51.3 contra a main (release-0.51.3 E2.1)

Lido o diff de `bin/`, `hooks/`, `scripts/`, `stacks/`, `tests/catraca.py`, `docs/hooks.md` e `docs/promocao-integrador.md` de origin/main (34e4738024341f094a1da0c98208dae54402b073) até o `commit:`, a marca, o corpo do PR 2001 e os testes que a catraca aponta. `agents/`, `skills/`, `templates/`, `docs/regras/`, `.github/` e `tests/config.json` não mudaram. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Achados
- A1 (recomendado) bin/forge-atualizar:282 · Na cópia parcial, o `forge atualizar` agora para antes de atualizar se os arquivos da develop não vierem pela rede do usuário (#1994). O CHANGELOG diz; o "Para quem atualiza" do corpo, não. Dizer no PR da main.
- A2 (recomendado) docs/promocao-integrador.md:11 · Na promoção, a `GIT_SSH_COMMAND` do ambiente deixa de valer; vale a `core.sshCommand` do usuário (#1987). O corpo e o CHANGELOG não dizem. Só afeta quem promove o Forge; dizer no PR da main.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza ou perca dado.

### Como os PRs se juntam
- **Hook de parecer e promoção (#1982, #1986, #1987, #1995):** o hook e o `scripts/promover-homolog.py` passam a ler o git pelo `git()` do `forge-check`. Cada um confere o endereço do `origin` com expressão própria; as duas aceitam as formas usuais em https e ssh. A diferença conhecida (ssh sem usuário) já é recomendação do #1987, e nela um dos dois recusa. Os três PRs do script mexem em trechos que se somam: config da cópia, busca, lista de arquivos e cabeçalho.
- **Atualização dos projetos (#1994) e endereço (#1986):** o `forge_sempre_atual.py` passa a importar o `forge_pareceres.py`, que o #1986 mudou. A expressão do endereço não entra nesse caminho, então o projeto com outra forja segue buscando a develop.
- **`forge-fechar` (#1981, #1991, #1996):** a comparação do patch com `--verbatim`, do primeiro, foi movida pelo terceiro para `parada_pelo_patch`, que a rodada real e o ensaio usam. O recomeço quando a base anda volta ao passo 1, então o head novo passa de novo por pareceres e checks, uma vez só e com o mesmo PR.
- **`forge-fechar` e catraca (#1996, #1983):** o título do PR da main leva a marca com as regras dos itens, na forma que a catraca lê. O rótulo segue do dono.
- **`forge-copia` e hook `agentes` (#1980, #1984, #1990, #1992):** o hook aceita só a base de objetos no caminho que o `forge-copia` usa, e a correção que ele indica é a forma que a ferramenta cria. No `forge-copia`, os três PRs mexem em trechos separados.
- **Abertura de PR (#1967, #1974):** a recusa sem `--brief` vem antes das conferências; a do teste que saiu só aparece com o brief passado. Não se escondem.
- **`bin/forge-check` (#1975, #1978):** trechos separados. Nenhum código em `bin/`, `hooks/` ou `scripts/` cita as funções que saíram.
- **`forge-testes` e `forge-mutante` (#1969, #1976, #1989):** o aviso de root e o filtro convivem na mesma rodada; a conferência nova do mutante só roda com código 0 e só troca aceite por recusa.
- **Testes (#1968, #1971, #1977, #1988):** não tocam `bin/` nem `hooks/`. Os dois testes do #1977 também usam o apoio de cópia do #1988.

### Marca e CHANGELOG
- Contra a develop em 15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f mudam só o `CHANGELOG.md`, as duas `plugin.json` e os 27 fragmentos apagados. Nenhuma linha de código.
- São 27 PRs, 27 fragmentos e 32 entradas: o #1984 traz duas, o #1990 quatro e o #1986 duas. Comparado por script, 26 entradas são idênticas ao fragmento e seis têm texto acertado: #1977, #1982, #1983, #1986, #1988 e #1995, as que o corpo lista.
- Os seis acertos estreitam a frase ao que o código faz. As entradas de código foram lidas contra o diff e dizem o que foi entregue.

### Corpo do PR 2001
- Os 27 PRs do corpo são os 27 merges de PR do git desde a main. Os dez com rótulo conferem com os do GitHub.
- As 1206 linhas do `teto:` conferem: 951 acrescentadas e 255 removidas em `bin/`, `hooks/`, `scripts/` e `tests/catraca.py`.

## Regras afrouxadas da versão
- afrouxamento real: não. Nenhum dos 27 PRs enfraquece recusa, trava, limite ou asserção que protegia alguma coisa; os 81 pareceres da leva dizem o mesmo, e a leitura do conjunto não achou soma de mudanças que afrouxe.

| PR | Arquivo protegido | O que muda | Afrouxa? | Rótulo |
|---|---|---|---|---|
| #1967 | nenhum | texto da recusa na abertura de PR | não | sim |
| #1968 | nenhum | forma de carregar a ferramenta em 18 módulos de teste | não | sim |
| #1969 | nenhum | o `--vermelho` aceita filtro e diz que a prova foi restrita | não | sim |
| #1975 | `bin/forge-check` | forma das provas que o brief gera; a conferência é a mesma | não | sim |
| #1978 | `bin/forge-check` | sai uma frase impressa; quem exige o QA é a classe | não | sim |
| #1979 | `hooks/conformidade.py` | uma entrada a mais na lista das gravações | não | sim |
| #1983 | `tests/catraca.py` | a recusa diz a causa em dois casos | não | sim |
| #1985 | `hooks/_comum.py` | o registro de erros só escreve em arquivo comum | não | sim |
| #1986 | `hooks/parecer.py`, `bin/forge_pareceres.py` | leitura do remoto pelo git comum; endereço mais estreito | não | sim |
| #1989 | `bin/forge-mutante` | uma conferência a mais, que só recusa | não | sim |

**Pontos que parecem afrouxar e não afrouxam**
- #1986: a leitura do remoto aceita a config que o ambiente da sessão injeta; o endereço é conferido com ela e sem ela.
- #1997: o modelo `.env.example` em pasta com sinais no nome deixa de ser recusado por engano; o conteúdo segue varrido.
- #1969: o filtro era recusado e passa a valer; filtro sem par sai 2, e a prova restrita se declara na saída e no log.

### O que a catraca acusa contra a main
`tests/catraca.py --modo regras`, rodada aqui no `commit:`.
- **Contra a main:** rc 1, oito violações, todas `R-CONFORMIDADE`, as que o corpo lista: sete arquivos protegidos e um teste com valor esperado trocado (`tests/test_isencoes.py`), medido contra o head aprovado do #1986 (460731eaa677).
- **Em 2ff9c995a6e318120423266a92f568d4689c39ba**, que só acrescenta os pareceres de devops e de segurança aprovados sobre a marca: sete violações, só os arquivos protegidos. A de `tests/test_isencoes.py` saiu, como o corpo previa.
- **Contra a develop:** rc 0 no `commit:`.
- O PR para a homolog e o da main precisam do rótulo pelos sete arquivos. Nenhuma outra regra aparece.

### Os oito testes com valor esperado trocado
São os que a catraca aponta e os que o corpo lista. A proteção segue exigida:
- #1967 (2), `test_a_lista_para_em_cinco_arquivos` e `test_teste_removido_fora_do_brief_e_falta`: acompanham o texto novo da recusa; a recusa é a mesma.
- #1975 (3), em `test_conformidade_verde.py` e `test_pre_envio_brief.py`: a prova passa à forma sem variável, e a forma com variável segue recusada.
- #1977 (2): a varredura cobre `bin/` e `hooks/` inteiros, e a vez tem de nascer na pasta certa. Mais estritos.
- #1978 (1), `test_md_comum_com_review_e_sem_qa_passa`: exige a frase da classe e que a antiga não volte. A regra única passa a ser testada pela classe, com um caso a mais.

### Testes e CI
- ci: 68f00fdcf5cc26dc48aef797b5ad97fe06c5e39c verde
  Run 52743009079: suíte 10/10, teto de pulados, instalação, mutação, passos e verificações longas em success; catraca contra a develop em pass (run 52743009104). Só a `bateria` e a `bateria (pareceres)` esperam os pareceres.
- `scripts/promover-homolog.py --conferir-ref` no `commit:`: rc 1 só pelo que ainda não existia na hora (pareceres da release e conferência da entrega) e pelo teto de tamanho, declarado no corpo. Os 81 pareceres da leva saem todos aprovados, e a versão e o CHANGELOG passam.
- Sonda da busca nova do #1994 nesta cópia, completa: a busca da develop e a leitura dos arquivos saem com 0.
- Os 35 achados em aberto nos pareceres da leva são todos recomendados.
- Não verificado: suíte e mutação à mão (máquina carregada; valem as do CI), e `forge atualizar` e `forge voltar-versao` de ponta a ponta.
