---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-brief-prova-possivel
commit: 2bb3c00365b42b927343b3d7c636a3ac6e58f857
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-29
---
# QA: brief só pede prova possível (PR 1962, v052 E900.809)

Aprovado. As três contradições que o item descreve saíram: a entrega no Forge não pede mais os logs que o brief dispensava, o parecer não pede mais o remoto igual ao local, e os dois status de espera estão ditos. Restam dois achados baixos, que não bloqueiam.

afrouxamento real: não. O diff muda só o texto que o `brief gerar` escreve (`bin/forge-check`), sem tocar em conferência. A gravação da entrega continua exigindo a ponta da branch no `origin`, e a forma por pedido exige o CI do PR no head. Um ponto a saber: a prova de parecer deixou de ser do tipo `push`, então a entrega só leitura de etapa de parecer já não compara o remoto com o head por essa linha. Era a prova que o revisor, parado no commit, não podia dar.

- ci: 2bb3c00365b42b927343b3d7c636a3ac6e58f857 verde

Lido no `gh pr checks 1962` com o head em 2bb3c0036 e conferido depois pelos check-runs desse sha (23 success, 5 skipped). Fora dele ficaram os status de espera de parecer e de rótulo.

## Achados
- A1 (recomendado) bin/forge-check:12433 · a prova manda ler `gh pr checks` no Revisar-sha "com ele no head"; publicado o parecer de outro portão, o head muda e o comando já não lê esse sha. Visto nesta rodada. Saída possível: check-runs do sha.
- A2 (recomendado) bin/forge-check:6323 · a volta copia o `Pronto quando` anterior: brief gerado antes deste PR leva a prova antiga, com os dois logs, e o Entregar novo já não diz como gravá-los no Forge. Reproduzido em ensaio; só na transição.

## Critério → teste → resultado
Critérios tirados do cartão (E900.755) e do fragmento de changelog; o pedido não tem especificação com `CA-n`. Plano e parecer no mesmo arquivo, como o brief pede.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: no Forge, a entrega sai por pedido, sem logs, também na volta | `ProvaDaEntrega`, `ProvaDaVolta`; comando rodado sobre o brief selado real | com PR, sem PR, sem `gh`; pedido fora do clone | passou (A2 na transição) |
| CA-2: fora do Forge, o brief diz como gravar cada log | `ProvaDaEntrega`; ensaio ponta a ponta | diff de código, só documento, só teste | passou |
| CA-3: a lista de checks traz os status de espera e o commit que vale | `ChecksEParecer` | etapas de código e de parecer | passou (A1) |
| CA-4: o parecer prova o commit local | `ChecksEParecer` | cada etapa de parecer; etapa de código segue com `push` | passou |
| CA-5: nenhuma conferência muda de resultado | leitura do diff; suíte no CI | gravação da entrega | passou |

Os caminhos de erro são os de brief sem selo (recusa, rc 1) e de base local atrás do remoto (o gerador recusa). Permissões e acessibilidade: não se aplicam, é texto de linha de comando.

## Cenários e resultado real
Módulos rodados à mão, um por vez: `tests/test_brief_prova_possivel.py`, `Ran 10 tests`, OK; `tests/test_repo_codigo_brief.py`, `Ran 8 tests`, OK. A suíte é a do CI. O `git merge-tree` com a `develop` em 2c76bee não dá conflito.

Vermelho antes do verde:

```
vermelho: base=452dacc90991 head=2bb3c00365b4 módulos=test_brief_prova_possivel (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-brief-prova-possivel.md
contagem: prova (API ausente)=3; prova (asserção)=7
```

### Mutação (os 8 mutantes)
O job `mutação (specs do diff) (tests/mutantes/v052-brief-prova-possivel.json)` terminou em success no head (job 162560560252). O log não foi lido. O que o resultado prova:

- o job roda `forge-mutante` na spec com `--base` no primeiro pai do merge, e só sai 0 se cada mutante selecionado morrer, com o controle verde: sobrevivente dá 1; inválido ou sem veredito dá 2;
- a seleção foi refeita aqui, sem rodar testes, com a base 452dacc: entram os 8, porque há apoio de teste no diff (e a spec é nova);
- a spec não declara equivalente.

Logo, 8 de 8 mortos, por dedução do código de saída e da seleção, não por contagem lida. `forge-mutante --cobertura` lista as duas condições Python mudadas, ambas com mutante declarado.

### Ensaio dos briefs
Gerados com o `bin/forge-check` do head, em repositórios descartáveis. No Forge: código, review, QA e segurança. Fora dele: código e review, montados pela função do gerador, com a base e o PR simulados.

| Prova | No Forge | Fora do Forge |
|---|---|---|
| Entrega do autor | cumprível: a forma por pedido deu rc 0 sobre o brief selado real do item (head já conferido, então atalho); sem brief selado, o teste vê rc 1 | cumprida ao pé da letra: a receita passou pelo hook, e a conferência aceitou os dois logs, rc 0 |
| "diff só de teste ou de documento não precisa dos logs" | não se aplica | confirmado: rc 0 com os dois caminhos inexistentes, nos dois casos |
| `sha` do parecer | cumprível | cumprível |
| `gh pr checks` do parecer | cumprível só enquanto o Revisar-sha é o head (A1) | sem PR, o brief manda pedir o PR |

Não rodadas, por não mudarem neste diff: descrição do PR pela catraca, testes de tamanho de texto e testes afetados do autor.

Visto no ensaio e anterior a este PR (fora do diff, sem achado aqui; para triagem): a volta acrescenta `bin/forge-mutante --cobertura` também em projeto fora do Forge, onde esse caminho não existe.
