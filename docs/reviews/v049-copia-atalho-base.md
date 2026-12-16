---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-atalho-base
commit: b9962b0667a2488624ebb27eca0d0ae1282cf512
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049-copia-atalho-base (PR 1556, E1.2512, revalidação)

## Achados
- A1 (recomendado) scripts/jarvis:88 · o texto "sem saída, o registro ... não foi escrito" também sai quando o registro foi escrito e ficou vazio (a forge-copia falhou sem imprimir); "sem saída no registro $registro" diz o certo nos dois casos.
- A2 (recomendado) bin/forge-copia:1113 · a mesma URL com `usuario:senha@` vaza pelo caminho do clone: o motivo de `base_conferida` formata `url!r` e o aviso de :1246 o imprime; passe por `sem_credencial`. Linha anterior a este PR e fora do C4: vai como cartão, não segura o merge.

## Sondas

## Parecer
Aprovado. Revalidação só do delta `357ddab3..b9962b06` (64e05e6b e b9962b06), lido por `forge-check parecer delta`: `bin/forge-copia`, `scripts/jarvis`, as duas specs de `tests/mutantes/v049-copia-leve-c4*.json`, `tests/test_jarvis_base_abertura.py` e `tests/test_jarvis_limpa_wt.py`. Os achados do parecer anterior que ficaram fora do delta (A2 e A3, recomendados) seguem como estavam.

- A1 anterior resolvido: a guarda que lia o texto da ferramenta virou `[ ! -x "$ferramenta" ]` (scripts/jarvis:75), a mesma do limpar_ao_fechar. O teste agora tira o bit de execução (`chmod 0o644`) e confere o comportamento, não o texto da fonte; o mutante dessa guarda em `tests/mutantes/v049-copia-leve-c4.json` foi reescrito com o `de` novo e morre.
- `tests/test_jarvis_limpa_wt.py` (fora da lista do brief do autor): o `FORGE_BASE="0"` é necessário. Com a guarda `-x`, a forge-copia falsa (executável) desse teste passa a rodar na abertura e suja o registro. Sonda: tirei a linha na minha cópia e `tests.test_jarvis_limpa_wt` deu 18 falhas; com ela, verde. A mudança é mínima e o comentário diz por quê.
- Segurança A1: `sem_credencial` (bin/forge-copia:605) tira o userinfo só na recusa do origin fora da lista (:1080), o único ponto do `base --atualizar` em que a URL pode ter `@` (as mensagens de :1150, :1155 e :1168 vêm depois do `fullmatch` de `URL_DA_BASE`, que não aceita `@`). O `umask 077` fica numa subshell, então não vaza para a sessão, e o `|| rc=$?` continua pegando o rc. O teste usa a forge-copia de verdade e confere a tela, o registro e o modo 0600; o mutante que devolve a URL crua (bin/forge-copia:1080, em `tests/mutantes/v049-copia-leve-c4-2.json`) morre.
- QA A1 a A3: os segundos vêm da forge-copia (stub que dorme 2 s, com faixa de 2 a 30); bordas de `FORGE_BASE` (`2`, `01`, `10`, `-1`); registro que não se escreve dá aviso sem linha vazia (com o texto do A1 acima).

Ferramentas, rodadas na cópia: `shellcheck scripts/jarvis` limpo; `python3 -m unittest tests.test_jarvis_base_abertura tests.test_jarvis_limpa_wt`, 39 testes OK; `bin/forge-mutante --cobertura --base 357ddab3`: guardas do delta cobertas (scripts/jarvis:75, a guarda do `-x`; :82, o `|| rc=$?` da subshell, com três mutantes nas duas specs), sobram só textos sem guarda (:68 `local`, :87 `|| true` do `tail`); `bin/forge-mutante --ids` com os mutantes de scripts/jarvis:75, :82 e bin/forge-copia:1080: os três morreram. As duas entradas editadas na spec `v049-copia-leve-c4.json` são deste PR, ainda fora da develop, e acompanham o texto novo da guarda.

Regras de leitura: nomes claros, função curta e com docstring que cita a origem; sem duplicação nova. Teto H1: o delta acrescenta ~10 linhas de código, e o item continua bem abaixo de 150. Commits em Conventional Commits.

CI: o run do head (49749777458 e catraca 49749777323, `headSha` b9962b06) está concluído e verde, fora `bateria (espera parecer)`, que espera os pareceres.

- ci: b9962b0667a2488624ebb27eca0d0ae1282cf512 verde
