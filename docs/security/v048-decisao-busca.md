---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-decisao-busca
commit: f25e5ff7109fb94c911cd7427bb273c6e06a3514
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.996, PR 1092, 1ª rodada)

Escopo: diff e5a9d87f..f25e5ff7 contra a develop (`bin/forge-check` `cmd_anotar`, `bin/forge_dono.py` `busca_antes_de_perguntar` e o `_falas`, testes, mutantes, fragmento de changelog).

`gh pr checks 1092`: CI (run 46596163117, headSha f25e5ff7 conferido, `success`) com suíte 1/5 a 5/5, instalação, teto de pulados e árvore provada em `pass`; pendentes só a espera do parecer e a do rótulo.

Gatilhos: controle da fábrica (`cmd_anotar`, catraca com rótulo afrouxa-regra), analisador de entrada (refs e citação por regex), leitura de arquivos do repositório e da pasta de ordens.

## Achados
- A1 (recomendado) bin/forge_dono.py:741 · o laço dos outros pedidos abre todo `*.md` que não é link, sem conferir arquivo regular: um FIFO `docs/pedidos/z.md` prende o `anotar --tipo pergunta` para sempre (S1) e a pergunta ao dono não se grava; correção: `outro.is_file()` como no quadro (:737).

## Sondas
- S1 · FIFO `docs/pedidos/z.md` ao lado de `p.md`, `busca_antes_de_perguntar(raiz, p.md, texto, "pergunta #1", "custo")` sob `timeout 10` · espera: retorno com aviso de busca parcial · obtido: rc=124 (preso na abertura do FIFO)

## As três perguntas
1. **Só aperta.** A busca roda só com `tipo == "pergunta"` e sem recusa anterior (`bin/forge-check:6081`); não zera recusa já dada (D5, E6 e forja seguem antes, :6050-6079) e o ramo `ordem` não é tocado. Quando não bloqueia, o fluxo é o de antes; a saída só ganha as linhas de aviso (`*busca`, :6119), com o mesmo rc. O `_falas` (`bin/forge_dono.py:571`) é refatoração do `perguntas_do_pedido` com a mesma regra de fechamento; o mutante PA-M2 (`tests/mutantes/v047-perguntas-abertas.json:19`) só acompanha a nova forma do código, com a mesma troca semântica. Nada que antes era recusado passa agora.
2. **Pergunta que afrouxa regra ou muda custo (`docs/regras/R-DECISAO.md:13`, :22, :27).** Bloqueio só com a mesma ref exata, o mesmo tipo e a decisão vigente com hora (`bin/forge_dono.py:704-708`). Pode bloquear por engano: a decisão atribuída à pergunta errada pelo `_respondida`, ou outra questão `afrouxa-regra` no mesmo PR. Nunca prende: a recusa diz o que citar, e citar `decisão de HH:MM` (forma curta ou com data e `h`) libera; uma decisão `afrouxa-regra` não bloqueia pergunta `custo` no mesmo PR. Sondas de apoio (não provam bloqueante): pergunta sem citação, bloqueada com a instrução; `revisar a decisão de 10:05 sobre #1092`, liberada; `Decisão do dono de 2026-11-30 10h05 sobre PR 1092`, liberada; tipo `custo` contra decisão `afrouxa-regra`, liberada. Falha de leitura vira aviso de busca parcial e não bloqueia (:735-751); a exceção é o FIFO do A1, que prende em vez de avisar.
3. **Leitura dos arquivos.** KANBAN.md: sem link, só arquivo regular, teto de 8 MB e `replace` (:736-738). Outros pedidos: sem link, teto, erro de decodificação vira aviso (:741-746), mas falta conferir arquivo regular (A1). Ordens: pela leitura do hook `ordens` (`hooks/ordens.py:54`: base real, `O_NOFOLLOW`, `O_NONBLOCK`, regular, 64 KiB); o `sys.path` é restaurado no `finally` (:722-727) e só a pasta `hooks/` do próprio plugin entra. A saída passa por `_limpo` (controle e `|` fora, corte em 120). Regex sem retrocesso quadrático: 600 mil caracteres adversos por padrão em até 0,4 s; um pedido de 3,9 MB com 50 mil decisões e cinco vizinhos, 4,6 s.

## Detalhe dos achados
A1: evidência `bin/forge_dono.py:741-746` (o `_ler_com_teto`, :609, abre sem `O_NONBLOCK`). Caminho: processo local na sessão cria um FIFO com nome `.md` em `docs/pedidos/` (o git não carrega FIFO, então só local); toda pergunta ao dono daquele projeto trava até matar o processo, inclusive as de custo e exceção a regra. Severidade baixa (local, visível, sem ganho além de travar a própria pergunta; o mesmo padrão já existe no `cmd_abertas`, :627-631, fora do delta). Correção mínima: `if outro != arq and not outro.is_symlink() and outro.is_file():` no laço (e o mesmo no `cmd_abertas`, em cartão à parte). Esforço P. Dono: autor do PR (`developer`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e dos leitores chamados, `tests.test_forge_dono` nesta cópia (111 testes, OK) e as sondas acima. Scanner de segredos e SAST ausentes no ambiente (lacuna; o diff não traz credencial nem configuração).

- ci: f25e5ff7109fb94c911cd7427bb273c6e06a3514 verde
