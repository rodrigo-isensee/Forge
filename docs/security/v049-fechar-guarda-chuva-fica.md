---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-guarda-chuva-fica
commit: 5ba30c337a5b6a465efa9135ead98ab764d3501f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049-fechar-guarda-chuva-fica (E1.3578, PR 1696)

Primeira rodada. Lido o diff inteiro contra a develop (base 0e4dbca8): `bin/forge-fechar`, o teste, as duas specs de mutação e o fragmento.

## Gatilhos
Gatilhos: nenhum da lista (o diff não toca `hooks/`, `docs/regras/`, `.github/` nem `tests/config.json`); parecer pedido pelo brief, por ser a ferramenta que fecha a entrega.

## Achados
- A1 (recomendado) bin/forge-fechar:1288 · não explorável: o `--dry-run` imprime a coluna atual (`$de`) crua; ESC no título de seção do KANBAN.md chega ao terminal (reproduzido). Já era assim na develop e só quem escreve no quadro local o planta. Correção: `tr -d '[:cntrl:]'` ou `printf %q` na coluna.

## Sondas

## Detalhe dos achados
**Título do quadro com caractere de controle chega cru ao terminal? Não.**
- O aviso (`bin/forge-fechar:1279`) traz só o ID, já validado na forma, e texto fixo. `test_controle_na_linha_do_guarda_chuva_nao_sai_no_aviso` cobre ESC, BEL e U+009B, com mutante próprio.
- `linha_do_cartao` passou a devolver `<seção>|<coluna Cartão>`, mas `coluna_do_cartao` corta o título em `${col%|*}` (`:1253`). A célula não contém `|`, então o corte tira só ela. Sonda com título comum cheio de controle: nada dele saiu no `--dry-run`.
- O que sai cru é o nome da **seção** (A1), não o título. A impressão existia nas duas linhas de `--dry-run` que o PR trocou por `ensaiar_cartoes`; o PR não a cria nem alarga. Severidade informativa, esforço P, dono `tech-lead`.

**O aviso esconde pendência que antes fazia o comando falhar? Não.**
- Antes, o código 3 vinha do `forge-check movimento` que falhava (`cartao_pend=1`). Para o guarda-chuva com destino Pronto, o movimento deixou de ser tentado, então não há movimento a refazer: é o comportamento pedido, e o aviso sai no stderr.
- Sonda com o `movimento` falhando, em quadro fictício: só o guarda-chuva dá código 0 com o aviso; guarda-chuva mais cartão comum dá código 3, com o comando do comum. A pendência do cartão seguinte não se perde.
- `pendencia` (limpeza), CI do push (código 5) e a prova do merge não passam por `cartao_parado`; `mover_cartoes` segue chamada nos mesmos dois pontos (`:2486` e `:3062`).
- Limite: quem dá a um cartão comum o título "Guarda-chuva..." o deixa fora de Pronto. O efeito é um cartão parado e avisado, sem ganho de acesso, e o corpo do PR o traz como critério de reversão.

Sem KANBAN.md legível ou sem a linha do cartão, `guarda_chuva` dá falso e o cartão anda como antes. O título só entra em comparação de texto no shell e o ID entra no `awk` por `-v`, já validado: sem avaliação nem comando novo.

Afrouxamento real: não. Nenhum portão, check, parecer ou prova de merge muda; a ferramenta passa a mover menos cartões.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do 5ba30c33 (run 51445829723, `headSha` igual, `completed success`): suíte 1 a 10, instalação, teto de pulados e mutação das duas specs do diff verdes. Pendente só `bateria (espera parecer)`.
- ci: 5ba30c337a5b6a465efa9135ead98ab764d3501f verde

Rodados aqui: `tests.test_fechar_move_cartao` (43 testes, OK), quatro sondas em quadro fictício e o lint de shell em `bin/forge-fechar` (sem aviso). Mutação só pelo CI. O `gitleaks` não está no PATH: o diff foi lido inteiro e não traz segredo.
