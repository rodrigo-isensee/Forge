---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-agente-preso-shell
commit: 657f0f7dfdfa353c26f1c57b888a65806570aa2b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-19
---
# Review: v049

## Achados
- A1 (recomendado) hooks/segundo_plano.py:106 · a rodada não se liga ao shell vivo: recusas da entrega de antes do lançamento contam, e o shell novo passa na 1.ª chamada (sonda recusas(3)+lancado(): rc=0, valvula 3). Sugestão: zerar a rodada no ids.append (linha 135), com teste.

## Sondas

## Parecer
Aprovado (E1.2977, PR 1601, head 657f0f7d). Faz o que o cartão AGENTE-PRESO-ESPERANDO-SHELL pede para o P1c, só em `hooks/segundo_plano.py` e no teste dele: `blocos` e `contar_rodada` leem a rodada do mesmo transcript e das mesmas linhas de sidechain do P1a; `principal` abre a válvula só com shell vivo e `recusas >= VALVULA`. +38 −7 no hook (H1 dentro do teto), um comportamento; o hook segue fora do `hooks.json` (inerte até o P1d). Commits em Conventional Commits, teste vermelho primeiro (03b59572), código, mutantes e fragmento em `changelog.d/` separados. Desenho curto, medida e critério de reversão no corpo do PR (R-DECISAO).

Recusa legítima fora da válvula: segue valendo. Com shell vivo e menos de 3 recusas na rodada, o ramo `bloquear` é o mesmo e a mensagem não mudou; sem shell vivo, nada muda nem se grava (`test_sem_shell_vivo_nao_marca`, mutante SPC9); a dúvida continua com a marca própria e a válvula não vira dúvida (`valvula()` confere `motivos() == []`). A exceção é o A1, dentro da válvula: a contagem não é zerada por um shell novo, e a recusa R-TETO desse shell pode não aparecer nenhuma vez. Fica como recomendado: o desenho revisado no portão define a rodada como "zera só na entrega aceita", e hoje nenhum outro hook recusa a entrega.

Forja da contagem pelo agente: não achei caminho. Só contam blocos `tool_use` de nome `SubagentHandback` em linha `assistant` e `tool_result` com `is_error is True` (booleano) em linha `user`, ligados pelo id, e só em sidechain (`test_so_o_erro_da_entrega_conta` com os 6 casos, os mutantes SPC10 a SPC12 e os do primeiro arquivo). Texto de saída do Bash fica dentro de uma string de `content`, não vira bloco; o agente não escreve no próprio transcript (sandbox, parecer do P1a). Repetir o mesmo `tool_use_id` em três resultados conta 3 (sonda local), mas só o Claude Code grava resultado, então não há gatilho. Entregas inválidas de propósito antecipam a válvula, mas custam o mesmo que as 3 recusas que o desenho já aceita (A13).

Afrouxamento real: sim. Com o hook ligado (P1d), a 4.ª entrega com shell vivo passa, marcada com `segundo_plano: valvula` no erros.log. Hoje o hook está inerte e o efeito é nenhum. O título declara `[afrouxa-regra: R-CONFORMIDADE]`, `hooks/` é controle protegido e o rótulo é do dono; o PR ainda está sem rótulo e em rascunho.

Regras de leitura do `praticas.md` que alcançam o diff (nomes, tamanho, duplicação; regras com ID): ok. Ferramentas citadas, sem refazer: mutação das duas specs do diff verde no CI (`mutação (specs do diff)` dos dois JSON), catraca e conferência verdes. À mão, só a suíte do item: `python3 -m unittest tests.test_hook_segundo_plano`, 36 testes OK no 657f0f7d.

- ci: 657f0f7dfdfa353c26f1c57b888a65806570aa2b verde
Run 50528259924 (headSha 657f0f7d): todos os checks pass; `bateria (espera parecer)` pendente por esperar o parecer.
- suíte: rc=0 módulos=tests.test_hook_segundo_plano
