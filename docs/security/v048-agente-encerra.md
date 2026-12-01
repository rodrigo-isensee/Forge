---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-agente-encerra
commit: ddc326518f78c4a6ef16e6547b540499cb7bb0f5
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (E14.849, agente encerra na entrega conferida; etapa E14.881)

Diff lido: `7cc653a3b...ddc32651` (hooks/agentes.py, testes e mutantes novos, fragmento do changelog). ci: `gh pr checks 1077` no head ddc32651, todos os checks exigidos pass (suíte 1/5 a 5/5, bateria, catraca, instalação). Rodados aqui: `tests/test_agente_encerra.py` (19 OK) e as três sondas abaixo.

## Gatilhos
Gatilhos: hook de controle (teto de agentes, R-TETO), liberação de vaga, leitura de arquivo de controle (pedido, brief)

## Achados
- A1 (bloqueante) hooks/agentes.py:818 · A conferida não é presa ao registro: qualquer `entrega conferida` depois do selo, com commit da branch, encerra todo agente com aquele brief ou na mesma branch, inclusive a instância nova lançada depois dela (jarvis.md:30) e o revisor paralelo. Vaga liberada com o agente rodando.
- A2 (bloqueante) hooks/agentes.py:868 · Sem a ref da `Base:` (local e origin), `fora` fica vazio e o rev-list traz o histórico inteiro: a conferida de um commit já na base encerra o agente (falha aberta). Use o `Base-sha:` do brief ou não encerre sem a base resolvida.

## Sondas
- S1 · registro novo (id B, mesmo brief, `desde` posterior à conferida) em `encerrar_conferidos` com o pedido `selo; entrega conferida <sha da branch>` · espera: B segue ativo · obtido: ativos [] e B em autores
- S2 · brief com `Base: base-apagada` (ref inexistente) e pedido `selo; entrega conferida <sha do commit da develop>` · espera: agente segue ativo · obtido: ativos [] (encerrado)
- S3 · dois registros na mesma branch (briefs p1-tech-lead-1 e p1-qa-1, ambos selados) e uma só `entrega conferida` · espera: só o da entrega sai · obtido: ativos [] (os dois saem)

## Detalhe dos achados
As sondas rodam como subclasse de Encerra em tests/test_agente_encerra.py (mesmo fixture do autor), chamando agentes.encerrar_conferidos diretamente.

**A1.** Evidência: `hooks/agentes.py:813-821` (`conferidas_depois_do_selo` aceita qualquer conferida posterior ao selo) e `hooks/agentes.py:872-893` (nenhuma comparação com o `desde` do registro nem com a etapa da conferida). Caminho: o fluxo documentado em `agents/jarvis.md:30` manda, sem a instância (sessão reiniciada), abrir uma nova com o mesmo brief; na revalidação, a conferida do autor da volta já está depois do selo do brief de review, e a instância nova sai dos ativos no disparo seguinte (S1). Na rodada paralela, dois agentes de escrita na mesma branch saem juntos com a conferida de um só (S3). Efeito: a vaga volta à fila com o agente ainda rodando, e o teto (R-TETO) passa a admitir mais agentes que a parte da máquina; o registro some também do vigia de prazo. Severidade: média (controle de recurso local contornado sem intenção, pelo próprio fluxo). Correção mínima: contar só a conferida gravada depois do início do registro (a hora da linha contra o `desde`, ou o conjunto de conferidas já presentes guardado na reserva) e ligada à etapa do brief do registro (o `Cobre:`/etapa da conferência), mais um teste para cada sonda S1 e S3. Esforço: P. Dono: tech-lead (autor do E14.849).

**A2.** Evidência: `hooks/agentes.py:863-869` (`so_da_branch`: `fora` só com as refs que resolvem). Caminho: brief cuja `Base:` não existe na cópia principal (base empilhada já apagada, nome sem fetch) faz `git rev-list <head>` sem exclusão; a conferida de outro item que já está na história encerra o agente (S2). Severidade: baixa (depende da ref faltar), mas é falha aberta num controle, contra o próprio comentário da função. Correção mínima: excluir pelo `Base-sha:` do brief (sempre presente; o `forge-check entrega` o exige) ou devolver conjunto vazio quando nenhuma ref da base resolve; teste com a S2. Esforço: P. Dono: tech-lead.

Conferido sem achado: leitura do pedido sem seguir link e com teto de tamanho (`ler_pedido`), brief só de `docs/briefs/` com o sha256 da reserva, `Branch:`/`Base:` filtrados por `REF_SEGURA` e prefixados por `refs/` (sem injeção de opção no git), exceção mantém o agente ativo, linhas de portão no pedido só pela ferramenta (`hooks/conformidade.py:65` e o bloqueio M1), `historico_perdido` só afeta o aviso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas da skill ausentes no PATH (gitleaks, semgrep): lacuna registrada; o diff não toca segredos nem dependências.
