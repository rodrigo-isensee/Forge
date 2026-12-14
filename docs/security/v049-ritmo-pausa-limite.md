---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-pausa-limite
commit: e2c127271745d6705e593d2f698ccb3f8f7010c4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2190, PR 1490, 1.ª rodada)

- ci: e2c127271745d6705e593d2f698ccb3f8f7010c4 verde

`gh pr checks 1490` no head e2c12727: todos os jobs concluídos e verdes (suíte 10/10, instalação, mutação das duas specs do diff), fora `bateria (espera parecer)`, que espera este parecer. `tests/test_ritmo.py` local: 44 testes OK.

## Gatilhos
Gatilhos: leitura de arquivos locais fora do repositório (`~/.claude/projects`), entrada não confiável lida por analisador (linhas JSONL das transcrições), escrita no quadro por subprocesso (`forge-check movimento`).

## Achados
- A1 (bloqueante) bin/forge-ritmo:207 · Sessão `*.jsonl` que é fifo trava `forge ritmo` sem prazo: só link e mtime são conferidos antes do `open`. Novo alcance: sem `limite_conta` (o padrão), as sessões antes nem eram lidas. Sonda S1. Correção: pular o que não é arquivo regular (`stat.S_ISREG` do `stat`), também em `:158`.

## Sondas
- S1 · mkfifo <casa>/.claude/projects/<pasta do projeto>/f.jsonl; forge ritmo num projeto com .forge/config.json `{}` (HOME=<casa>) · espera: rc 0, fifo ignorado · obtido: sem retorno em 15 s (timeout do subprocesso)

## Detalhe dos achados
**A1.** Evidência: `bin/forge-ritmo:207-209` (`retomada_do_limite`) confere `is_symlink()` e `st_mtime` e abre o arquivo; fifo com mtime recente passa e o `open` bloqueia esperando um escritor. O `main` (`:267-270`) chama a função sempre que a linha é `não medido`, o que inclui o projeto sem `limite_conta`; antes deste PR, nesse caso, nada em `~/.claude/projects` era aberto. O mesmo padrão já existia em `uso_da_janela` (`:158-160`), alcançado só com `limite_conta` dado. O próprio PR protege o `historico.md` contra fifo (`:231`), mas não as transcrições, que a etapa E1.2190 cita pelo nome. Caminho de ataque: quem escreve na pasta de sessões do projeto (processo do próprio usuário fora do sandbox; o sandbox dos agentes nega escrita em `~/.claude/projects`) deixa um fifo `*.jsonl`; o próximo `forge ritmo` do usuário ou do Jarvis fica preso. Severidade: baixa (negação de serviço local de um comando interativo, sem vazamento nem escrita), bloqueante por ser defeito provado no delta e requisito nomeado na etapa. Correção mínima: em `:207` (e em `:158`, uma linha), trocar a condição por `sessao.is_symlink() or not stat.S_ISREG((st := sessao.stat()).st_mode) or st.st_mtime < inicio.timestamp()`, ou abrir com `os.open(..., O_RDONLY | O_NONBLOCK)` e conferir `S_ISREG` pelo `fstat`; mais um subcaso `fifo` no `test_sessao_velha_ou_link_nao_e_lida`. Esforço: P. Dono: tech-lead (autor do E1.2183).

**Conferido sem achado (sondas locais, casa temporária, sem rede):**
- Texto da transcrição não chega ao quadro: só `status == "rejected"` é comparado e só `resetsAt` (número) vira data; o cartão, o título e o motivo saem de `strftime` (`:229`) e o subprocesso recebe lista, sem shell (`:233-235`, `:239`). Sonda com `| INJ |` e `## Pronto` em outros campos: cartão `PAUSA-LIMITE-<data>` criado, `INJ` ausente do `historico.md` e do `KANBAN.md`.
- `resetsAt` fora da forma (NaN, ±Infinity, 1e400, texto, booleano, lista, objeto, inteiro de 20 dígitos, negativo, 0, passado, mais de 7 dias) e 100 mil `[`: rc 0, nenhum cartão (`:213-215`, teto em `:219`).
- Arquivo velho (mtime fora da janela) e arquivo-link: não lidos (`:207`); pasta de sessões link: `:203`; subpasta link para as sessões de outro projeto: o `rglob` não desce nela (sonda: nenhum cartão).
- `historico.md` fifo ou link: aviso, sem registrar e sem travar (`:231-232`); a leitura (`:237`) antes de chamar o movimento evita cartão repetido.
- Pasta de sessões de outro projeto com o mesmo nome achatado (`:146`): é a convenção do próprio Claude Code e o limite é da conta inteira; a recusa vista ali vale para este projeto. Sem caminho de ataque.

**Cartão (fora do delta, G1.2):** `docs/kanban` como link de diretório: o `forge-check movimento` confere só se `historico.md` é link (`bin/forge-check`, `cmd_movimento`) e grava o `historico.md` no alvo do link (sonda: arquivo criado no alvo). O `forge ritmo` só herda esse caminho; o conteúdo gravado é a linha fixa do cartão. Proposta: o `movimento` recusar `docs` ou `docs/kanban` que seja link, como já faz com o arquivo. Dono: tech-lead.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas locais em Python (`python3 -I`, casa trocada por pasta temporária no ambiente do subprocesso, sem rede). Sem varredura de segredos nem SAST: o delta não traz configuração, dependência nem segredo.
