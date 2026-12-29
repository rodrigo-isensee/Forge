---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-vizinhos
commit: ab98566db316abffdf5aa7cc39e52ce242c4689b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, prazo do git na raiz do forge-testes e na spec do forge-mutante (E900.773, PR 1950)

Aprovado, sem achado no diff. O prazo estourado nos dois pontos continua sendo recusa: só troca a saída 1 pela 2, com uma linha de motivo.

Gatilhos: controles do Forge (`bin/forge-mutante` está em `PROTEGIDOS`, `tests/catraca.py:56`).

- ci: ab98566db316abffdf5aa7cc39e52ce242c4689b verde

afrouxamento real: não. Nenhuma recusa vira aprovação, nenhuma conferência deixa de rodar antes de um veredito e nenhuma asserção de teste saiu. A catraca pede o rótulo só porque `bin/forge-mutante` é arquivo protegido.

## Achados

## Sondas

## Respostas ao brief
1. **A falta de veredito pode passar por aprovado em quem chama?** Não achei caminho. Os chamadores que decidem algo tratam a saída 2 como recusa:
   - CI do PR: o passo da mutação repassa o código da ferramenta (`.github/workflows/ci.yml:879`), e o que não é zero reprova o job.
   - CI diário: todo código diferente de zero marca a rodada como ruim (`.github/workflows/diario.yml`, passo "Mutantes da fatia").
   - pre-push: o plano que não sai com zero não é aceito e cai no caminho da suíte (`.githooks/pre-push:601`); na execução, só a saída 3 tem tratamento próprio, e a 2 termina em "testes do Forge falharam", com saída 1 e sem gravar prova.
   - `bin/forge_pronto.py`: a saída 2 fica "não verificável" e nunca vira 0. Confirmado com um passo de mentira que sai 2.
   - `scripts/conferir-reversao.py`: sem o commit, a saída 2 vira "sem-veredito" em vez de "nao-reverte"; nunca "reverte".
   - `scripts/placar-mutacao.py`: a saída 2 com esta linha conta como falha, como a 1 contava; é placar, não portão.
2. **O prazo estourado de propósito pula a conferência da spec contra o commit?** Não. O retorno com 2 vem antes de escolher os mutantes do diff, de pedir a vez e de rodar (`bin/forge-mutante:2114-2120`): sem a conferência, nada executa e nenhum resultado de mutante sai. Quem força o estouro só consegue a própria recusa. Outro erro do git nesse ponto segue subindo, com saída 1.
3. **A mensagem expõe algo?** Não. O texto traz só o subcomando do git e o nome da classe do erro (`bin/forge_apoio_testes.py:192`), sem caminho, argumento, variável nem saída do git. No `forge-mutante` a exposição diminui: antes saía o rastro de erro completo, com caminhos da máquina.

A distinção entre prazo e outro erro usa a exceção de origem (`erro.__context__`), que o `from None` do apoio preserva. O erro de código de saída do git não tem essa origem e segue como antes.

## O que foi conferido
- `tests/test_prazo_do_git_sem_veredito.py` no head revisado: 13 testes verdes aqui, com os dois pontos novos e o controle de outro erro em cada um.
- CI do head revisado: as 10 partes da suíte, a instalação, as verificações longas e a mutação da spec do diff verdes; pendentes só os checks que esperam o parecer e o rótulo.

## Limites
- O estouro foi injetado pelo teste; o prazo real não foi esperado.
- A mutação não foi rodada aqui: vale o job do CI, lido pelo estado do check, sem abrir o registro.
- A leitura do estado da árvore logo depois da conferência da spec (`bin/forge-mutante:2121`) ainda sai 1 com erro cru no prazo, como na develop. Também é recusa, e o PR a declara fora da entrega.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código e dos chamadores, o teste do diff, uma sonda local e o estado do CI. O `gitleaks` não está no ambiente: a busca de segredo no diff foi por leitura, sem ocorrência.
