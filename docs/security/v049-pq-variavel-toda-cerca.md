---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: bf6f21888e0c707794d96435da92103e2a77176c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049, guarda de variável em toda cerca (PR 1462, E1.2028)

Diff lido: abe1253d..bf6f2188, `tests/test_pq_sem_variavel_skills.py:34-68` (`_cercas`, `blocos`, `sem_blocos` no lugar do `BLOCO` só bash), o teste novo `:125-130`, a spec `tests/mutantes/v049-pq-variavel-toda-cerca.json` e o fragmento `changelog.d/v049-pq-variavel-toda-cerca.md`. O head remoto 38c43452 só soma os pareceres de review e QA. Nenhum código de produção, hook, workflow ou controle em `bin/` mudou. 1.ª rodada.

- ci: bf6f21888e0c707794d96435da92103e2a77176c verde

## Achados
- A1 (recomendado) tests/test_pq_sem_variavel_skills.py:37 · não explorável: o hook conformidade segue recusando o comando na hora; perde-se só o aviso. A abertura com texto ("```bash title") faz o fechamento virar abertura e o bash seguinte sai como prosa; o recuado também deixa de ser lido. Regressão contra abe1253d (S1, S5).
- A2 (recomendado) tests/test_pq_sem_variavel_skills.py:42 · não explorável: mesmo motivo do A1. Já na base: "``` bash", "```zsh", "~~~" e cerca sh recuada passam sem leitura; ou ler essas formas, ou declarar o limite no docstring (:4 ainda diz "o bloco bash inteiro").

## Sondas

## Gatilhos
Gatilhos: nenhum (o delta só muda um teste de consistência entre o texto da skill e o hook; o controle de segurança é o hook `conformidade`, intocado).

## Detalhe dos achados
**O que a guarda é.** Ela lê as linhas de comando de `skills/esperar-estado/*.md` e as passa pelo hook `conformidade` real, para que a skill não mande copiar um comando que o hook recusa (variável `$TMPDIR`, `$?` fora da forma aceita). Ela não decide nada na hora da execução: quem barra é o hook, a cada chamada do Bash.

**Caminho de ataque, pedido pelo brief ("uma skill com comando perigoso que passa sem leitura").** Não há. (1) Se a skill traz, numa cerca que a guarda não lê, um comando que o hook recusa, o agente que o copia é barrado pelo hook: o custo é uma volta perdida, não execução. (2) Se a skill traz um comando perigoso que o hook aceita, a guarda nunca o pegaria, com ou sem cerca lida: ela não é filtro de perigo, só espelho do hook. (3) Quem escreve em `skills/` passa por PR com review, QA e CI; a cerca é visível no diff. Nenhuma das lacunas abre execução, vazamento nem contorno do hook. Por isso A1 e A2 vão como `não explorável:`; pelo lado funcional, o A1 continua bloqueante no review e no QA (regressão provada), e a correção deles fecha também o A1 daqui.

**Sondas executadas** (cada entrada vira `novo.md` numa cópia da pasta; "head" é `comandos()` e `recusas()` de bf6f2188 contra o hook real; "base" é o `BLOCO` de abe1253d):
- S1 "```bash title\nls\n```\n\n```bash\n<envio> > $TMPDIR/x\n```": base lê o comando; head devolve só um bloco vazio, 0 recusas (A1).
- S5 "1. passo\n   ```bash\n   <envio> > $TMPDIR/x\n   ```": base lê; head 0 recusas (A1; o brief listava o recuo como lacuna antiga, mas o bash recuado a base lia).
- S2 "``` bash", S3 "```zsh", S4 "~~~bash": nem base nem head leem (A2).
- S6 fim de linha CRLF: o `read_text` normaliza; head lê e recusa (não é lacuna).
- Corpus atual: as 4 cercas da pasta (`SKILL.md:21,45`, `envio-longo.md:30,50`) são todas "```bash" colado e sem recuo; nenhuma forma das lacunas existe hoje.

**A prova do "volta a só bash" basta.** Vermelho manual meu, em cópia: troquei a lista de linguagens de `:42` por só bash e rodei o módulo: `FAILED (failures=4)`, uma por marca ("", sh, shell, console) do teste `:125`; no código do head, 4 testes OK. O `forge-mutante` não muta arquivo de teste, então essa é a prova possível para o "só bash"; para o parse (A1) não há teste que caia, o que o QA já cobra.

**Correção mínima** (dono: o autor da branch; esforço P): abertura com recuo, três ou mais crases ou tis, espaço opcional antes da marca e texto livre depois dela; fechamento pelo mesmo caractere com comprimento igual ou maior; linguagens lidas: vazio, bash, sh, shell, console, zsh (sem distinguir maiúscula); teste com duas cercas seguidas em que a primeira abre com texto. Se o limite ficar, o docstring o declara.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática do diff; sondas S1 a S6 rodadas aqui pelo `recusas()` do head contra o hook real; `python3 -m unittest tests.test_pq_sem_variavel_skills` no head (4 testes, OK) e no vermelho manual (4 falhas). A suíte inteira vale pelo CI verde de bf6f2188. Sem segredo nem dependência no delta: varredura de segredos e de dependências não se aplica.
