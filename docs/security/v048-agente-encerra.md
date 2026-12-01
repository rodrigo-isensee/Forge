---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-agente-encerra
commit: fcff0eb59fc835980779edd51a13d5be179724cb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.849, agente encerra na entrega conferida; confirmação de delta zero, etapa E14.947)

Confirmação (E14.947): forge-check parecer delta em fcff0eb5..ee430a5b, nenhum arquivo do domínio mudou (só os pareceres de review, QA e segurança); veredito mantido.

Delta lido na volta 1, E14.935 (`forge-check parecer delta`): `ddc32651..fcff0eb5`, no domínio só `hooks/agentes.py`; fora do domínio, testes, mutantes e o fragmento do changelog. A rodada anterior (reprovada, `a4324e02`) fica no git.
- ci: fcff0eb59fc835980779edd51a13d5be179724cb verde

Rodados aqui: `tests/test_agente_encerra.py` (28 OK) e as sondas S1 a S3 de novo, como subclasse de `Cenario` fora da árvore, chamando `agentes.encerrar_conferidos`.

## Gatilhos
Gatilhos: hook de controle (teto de agentes, R-TETO), liberação de vaga, leitura de arquivo de controle (pedido, brief)

## Achados
- A3 (recomendado) hooks/agentes.py:877 · não explorável: com a exceção `paralelo na mesma branch:` do Z10, dois briefs de entrega na mesma branch saem juntos com uma só conferida (sonda S3b: ativos []); a linha da conferida não diz a etapa. Só com exceção declarada pelo Jarvis; vira cartão.

## Sondas
- S1 · registro B, mesmo brief, `desde` 60 s depois do minuto da `entrega conferida <sha da branch>` · espera: B segue ativo · obtido: ativos [B], autores []
- S2 · brief com `Base: base-apagada` e `entrega conferida <sha do commit da develop>` · espera: agente segue ativo · obtido: ativos [A]
- S3 · registros na mesma branch, briefs p1-tech-lead-1 (Etapa codigo) e p1-qa-1 (Etapa qa), uma conferida · espera: só o da entrega sai · obtido: ativos [B], autores [A]

## Estado dos achados anteriores
- A1 corrigido: `hooks/agentes.py:817` conta só a conferida com hora a partir do `desde` do registro (o mesmo minuto não conta, falha fechada; `desde` fora da forma não encerra) e `:877` descarta o brief de parecer (`ETAPAS_DE_PARECER`). Testes: `ConferidaDoRegistro` (S1, S3, mesmo minuto, `desde` inválido).
- A2 corrigido: `:877` exige o `Base-sha:` do brief e `so_da_branch` (`:888`) sempre exclui `^<base_sha>`; sem o commit na cópia, o rev-list falha e nada encerra. Testes: `BaseQueNaoResolve` (S2, Base-sha que não resolve).

## Detalhe dos achados
**A3.** Evidência: `hooks/agentes.py:877` (o brief de entrega encerra com qualquer conferida da branch depois do selo e do `desde`). Caminho: o Z10 já barra a segunda delegação de escrita na mesma branch; só com a exceção explícita `paralelo na mesma branch:` dois escritores coexistem, e a conferida de um libera a vaga do outro (teto excedido em um). Severidade: baixa. Correção mínima: ligar a conferida ao `Cobre:` do brief (a conferência gravar a etapa) ou não encerrar registro cuja branch tem outro escritor ativo. Esforço: P. Dono: tech-lead.

Conferido sem achado no delta: `copia_do_brief` aceita só pasta filha direta de `~/.forge-contrib/wt` ou `<raiz>/.forge/wt` pelo caminho real (realpath), lida do brief cujo sha256 bate com a reserva; fora disso usa a raiz, que sem a branch não encerra. O git roda na cópia do próprio agente, mesmo usuário, sem fronteira nova. `hora_da_linha` lê a hora local, a mesma em que o forge-check grava (`bin/forge-check:6075`), e só é aplicada a linha já casada por `CONFERIDA_NO_HISTORICO`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas da skill ausentes no PATH (gitleaks, semgrep): lacuna registrada; o delta não toca segredos nem dependências.
