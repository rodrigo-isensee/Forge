---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1
parecer: aprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · PR 1033, FORGE-TESTES-NOME-PONTUADO-FRASE (volta 1, E14.558)

Head revisado `13cb1bcb7c7f8190c64c98389f7186bfd0b932d1`, Base-sha `5beee0a5511c59eb7b4cebea3d71989920584e8e`. Revalidação só do delta da 1.ª rodada (reprovada em `c4539e3a`, A1 bloqueante e A2 recomendado).

## Delta lido
- `forge-check parecer delta docs/reviews/v048-forge-testes-nome-pontuado.md`: intervalo `c4539e3a172373648174db80b8e70f66d578769f..13cb1bcb7c7f8190c64c98389f7186bfd0b932d1`, no domínio `bin/forge-testes`, `tests/mutantes/v048-faixa-forge-testes.json`, `tests/mutantes/v048-forge-testes-nome-pontuado.json`, `tests/mutantes/v048-forge-testes-nome-pontuado-2.json`, `tests/provas/v048-forge-testes-nome-pontuado-s1.md`, `tests/test_forge_testes.py`. Commits 3d571504 (`perf(testes)`) e 13cb1bcb (`test(provas)`).

## Ferramentas (citadas, sem refazer)
- ci: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1 verde
- `gh pr checks 1033` rc=0 no head: suíte 1/5 a 5/5 (python 3.12), bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), instalação, teto de pulados, árvore já provada, catraca e catraca (conferência) verdes.
- teste do item: `python3 -m unittest tests.test_forge_testes` OK (11 testes, 1,6 s).
- mutantes em 13cb1bcb: `tests/mutantes/v048-forge-testes-nome-pontuado.json` M1 a M8 morreram; `-2.json` M9 morreu (bin/forge-testes:452); `--ids M8 tests/mutantes/v048-faixa-forge-testes.json` M8 morreu (450).
- `bin/forge-mutante --cobertura --base c4539e3a`: linha 452 coberta por M9 e M2; as duas specs editadas aparecem como tal; nenhuma condição sem mutante.

## Leitura
- A1 resolvido. `cita_o_nome` compila o padrão uma vez, busca no texto cru e só chama `so_codigo` quando casa. O filtro não muda o resultado: o `so_codigo` só troca caracteres por espaço dentro de comentário ou docstring; isso só criaria casamento pelo `(?<!\w)` se o caractere antes do nome estivesse num trecho apagado e o nome fora dele, o que não ocorre (comentário vai até o fim da linha; docstring termina em aspas, não em `\w`, e string colada a identificador não é docstring). O lookahead e o `(?!py\b)` só perdem casamento com o apagamento.
- Medida de verdade: refiz a S1 (abaixo) com o bin inteiro de cada revisão; o head novo volta ao custo da base com a mesma saída (md5 `3ad892d5`, igual ao da prova do autor).
- Teste novo `test_texto_que_nao_cita_o_nome_nem_e_tokenizado`: troca `so_codigo` por um espião com `addCleanup`, prova o ramo que não casa (não tokeniza) e o que casa; é comportamento, não leitura da fonte. M9 morre por ele.
- M1, M2 e o M8 da faixa reapontados para as linhas novas, mesma guarda; M9 na spec `-2` (a primeira já tem 8).
- A2 resolvido: o comentário do IMPORTA voltou para a linha logo acima dele (bin/forge-testes:334).
- Teto H1: delta de 3 linhas de código; o item segue em cerca de 32 linhas, um comportamento.
- Commits: Conventional Commits em português, com a etapa.

## Achados
- A1 (recomendado) tests/provas/v048-forge-testes-nome-pontuado-s1.md:5 · A prova cita o head 08d845e9a, que não existe no histórico da branch (commit local antes do envio); o código medido é o de 3d571504. Trocar pelo SHA enviado. Não bloqueia: refiz a medida em 13cb1bcb (S1).

## Sondas
- S1 · '# sonda' em tests/test_pesos_teto.py; 'forge-testes --listar --base HEAD~1' com o bin/ de 5beee0a5, c4539e3a e 13cb1bcb, 3x · espera: head novo no custo da base, mesma saída · obtido: 1520/1394/1410, 4692/4314/4952, 1292/1319/1512 ms; md5 3ad892d5 nos três

## Parecer
Aprovado. O A1 está corrigido com o filtro no texto cru, que é sólido e não muda o plano; a medida confere; o A2 está resolvido; os mutantes do delta morrem e o CI do head está verde. O único achado novo é recomendado (SHA da prova).
