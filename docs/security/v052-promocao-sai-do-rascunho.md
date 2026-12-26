---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promocao-sai-do-rascunho
commit: 2fef098e3914c450b7108fc9bd8d557000b301a7
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, E900.425 (PR 1807)

Reprovado por um bloqueante, de correção pequena: a conferência da promoção nem sempre usa a mesma homolog que o hook acabou de confirmar no remoto. O desenho está certo: forma exata do comando, commit do remoto, falha fechada e prazo próprio.

Gatilhos: controles do Forge (`hooks/parecer.py`, `hooks/_comum.py`, `hooks/hooks.json`).

- ci: 2fef098e3914c450b7108fc9bd8d557000b301a7 verde

## Achados
- A1 (bloqueante) hooks/parecer.py:1081 · a conferência tem de julgar contra o sha da homolog lido do remoto. Hoje ela relê a referência local (scripts/promover-homolog.py:235) e a versão da homolog sai de leitura local (hooks/parecer.py:1026). Correção: passar o sha lido e ler sem substituição de objeto, com teste.
- A2 (recomendado) hooks/parecer.py:60 · exigir `--match-head-commit` no merge da promoção, igual ao commit conferido; hoje é opcional e aceita qualquer sha de 40 hex.
- A3 (recomendado) hooks/parecer.py:1062 · conferir que o `origin` da cópia é o repositório do Forge antes de tomar as refs dele como as do remoto.
- A4 (recomendado) hooks/_comum.py:3073 · com carga de 2,5 por núcleo ou mais, a linha de promoção fica com 7,5 s, e não 40 s: a promoção aprovada volta a ser recusada. Falha fechada; correção: decidir o prazo da promoção antes dessa saída.

## Sondas
- S1 · gh pr ready promocao/0.2.0 (brinquedo, marca sem parecer, estado local 1) · espera: rc=2 · obtido: rc=0
- S2 · gh pr merge promocao/0.2.0 --merge (brinquedo, parecer reprovado, estado local 1) · espera: rc=2 · obtido: rc=0
- S3 · gh pr ready promocao/0.2.0 (brinquedo, versão já na homolog, estado local 2) · espera: rc=2 · obtido: rc=0

## Respostas às perguntas
1. **O que ainda passaria sem a conferência inteira?** Comando, nenhum entre os testados: número ou URL do PR, aspas, lançador, `-R`, opção fora da lista, segundo comando na linha, shell com texto e `git merge` da branch recusam. Base diferente da homolog, PR fechado, de fork ou de outro commit recusam. Estado local, sim: A1 e, com menos peso, A3. No merge, os checks exigidos pelo servidor continuam valendo.
2. **O intervalo entre a conferência e a junção pede `--match-head-commit` obrigatório?** Sim, como recomendação (A2). O servidor exige os três checks no commit que entra, mas a conferência do hook vale só para o commit lido.
3. **O prazo de 45 s abre folga para os demais comandos?** Não. Eles seguem recusando em 3 a 7,5 s pelo vigia do próprio hook. O `timeout` maior adia o corte externo e não libera nada antes. Um `gh` parado recusou em 8,3 s.

## Há afrouxamento real de controle?
**afrouxamento real: sim.** O hook passa a aceitar do agente dois comandos que hoje recusa, e o PR declara isso.

- **Rascunho:** é o que a ordem do dono de 25/12, 22:14, manda.
- **Junção na homolog:** vai além das palavras da ordem. O corpo do PR diz isso, e a decisão é do dono.
- **Efeito do A1:** aceita além do declarado; por isso bloqueia.

**Risco com e sem a junção.** Sem ela, o agente só tira o PR do rascunho e nada entra na homolog por este caminho. Com ela, o `tech-lead` também junta pelo comando direto; os outros papéis seguem recusados pelo hook `conformidade`. O acréscimo é pequeno: a `R-FLUXO` já dá essa promoção ao `tech-lead`, o `forge-fechar` já a faz preso ao commit, e o servidor exige `bateria`, `bateria (python 3.14)` e `catraca`. A main não muda em nenhum dos casos.

## Provas
- `tests.test_hook_promocao_sai_do_rascunho`: 22 testes, `OK`, na cópia de revisão.
- Sondas só em repositório de brinquedo, com remoto local e `gh` falso. Nos controles, as mesmas marcas de S1 a S3, sem o estado local alterado, recusaram com `rc=2`.
- A4 medido com relógio falso e decisão de 15 s: libera com carga 0 e 2,0 por núcleo; recusa com 2,5 e 3,5.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas acima e o teste do diff. O `gh` real não foi exercitado nesses comandos.
