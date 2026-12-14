---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-pq-variavel-toda-cerca
commit: a0df797bc7bd3ee9870398a14eebf474bfa275bf
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PR 1462, guarda de variável em toda cerca, E1.2021; review E1.2026)

2.ª rodada, revalidação. Delta lido: `forge-check parecer delta docs/reviews/v049-pq-variavel-toda-cerca.md`, intervalo `bf6f2188..a0df797b`; no domínio só `tests/test_pq_sem_variavel_skills.py` (+45/-8, um commit: `fix(tests): guarda de variavel le cerca com texto, recuo, 4 crases, til e zsh; limite declarado`). Os outros arquivos do intervalo são os pareceres da 1.ª rodada. Sem código de produção; o teto H1 não se aplica.

- ci: a0df797bc7bd3ee9870398a14eebf474bfa275bf verde
  (`gh pr checks 1462` no head: 21 pass, 5 skipping, só `bateria (espera parecer)` pendente; `gh run list`: CI, Catraca e Obsoletas `completed success` em a0df797b)

## Achados
- A2 (recomendado) tests/test_pq_sem_variavel_skills.py:50 · condições do fechamento sem teste: tirar `info == ""` (ou a mesma marca, ou o tamanho) deixa test_d/e/f verdes. Sem `info == ""`, "```text / ```bash / x / ```" e um bash depois: o bash some. Subteste de cerca dentro de cerca.
- A3 (recomendado) tests/test_pq_sem_variavel_skills.py:46 · regressão sem gatilho na pasta lida: a linha "```foo``` e prosa" (crase inline no começo) vira abertura, o que o CommonMark não aceita (info de cerca de crase sem crase), e o bash seguinte sai como prosa; a base não casava. Nenhuma linha assim em skills/esperar-estado.
- A4 (recomendado) tests/test_pq_sem_variavel_skills.py:44 · o docstring diz que a cerca com recuo de 4 ou mais não é lida, mas a regex aceita qualquer recuo e a lê (sonda: "    ```bash" dá um bloco). O lado é o seguro (lê a mais); só o texto está errado.

## Sondas

## Parecer
**Aprovado.** O A1 da 1.ª rodada está resolvido e os três recomendados viram cartão depois do merge.

- **A1 (1.ª rodada), resolvido:** a linha de cerca agora casa recuo, 3 ou mais crases ou til e a info string inteira; a linguagem é a 1.ª palavra, em caixa baixa; o fechamento exige info vazia, a mesma marca e tamanho igual ou maior, como no CommonMark. A entrada da S1 (`text exemplo` e depois um bash com `$TMPDIR`) é o caso "texto" do `test_e`, verde no head. As sondas próprias também dão o resultado certo: cerca com til dentro de crase, crase de 3 dentro de cerca de 4, fechamento com espaço no fim e arquivo sem quebra de linha final.
- **Segurança A2 e QA A3 (formas extras e limite):** `test_f` cobre `` ``` bash``, `{attr}`, `zsh`, `Bash`, `sh` recuado, `~~~` e 4 crases; o limite está no docstring (1.ª palavra, `{.bash}`, citação), fora a frase do recuo de 4 (A4).
- **Mutantes, aplicados à mão** (o `forge-mutante` não muta arquivo de teste; a carga estava em load1 12 para 4 núcleos), numa cópia `git archive` do head, rodando `test_d`, `test_e` e `test_f`. **Mortos:** zsh fora da lista, `.lower()` removido, recuo fora da regex, til fora da regex, marca presa a 3 crases e info inteira no lugar da 1.ª palavra (todos `FAILED`). **Vivos:** as três condições do fechamento em `:50` (A2). Pela leitura, só a de `info == ""` perde comando; sem a mesma marca ou sem o tamanho, o bash seguinte entra num corpo maior e continua sendo lido. Não bloqueia: o parser está certo nas sondas, e o que falta é o teste do ramo.
- **QA A4 (prova do parse):** a prova manual do vermelho segue valendo, como na 1.ª rodada; os mutantes mortos acima a estendem ao parse novo.
- **Ferramentas:** `forge-mutante --conferir --base abe1253d`: "o trecho de cada spec do diff está no lugar"; `--cobertura --base bf6f2188` sem pendência (o delta não toca a spec). Suíte do item no head: `python3 -m unittest tests.test_pq_sem_variavel_skills`, `Ran 6 tests`, `OK`.
- **Commit:** a mensagem segue o Conventional Commits, mas sem acento ("variavel", "le"). É cosmético e fica sem cartão.
