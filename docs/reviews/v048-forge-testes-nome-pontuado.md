---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: c4539e3a172373648174db80b8e70f66d578769f
parecer: reprovado
revisor: forge:tech-lead
data: 2026-11-29
---
# Review: v048 · PR 1033, FORGE-TESTES-NOME-PONTUADO-FRASE (E14.506, 1.ª rodada, E14.533)

Head revisado `c4539e3a172373648174db80b8e70f66d578769f`, Base-sha `5beee0a5511c59eb7b4cebea3d71989920584e8e`. Um commit (c4539e3a, `fix(testes)`).

## Ferramentas (citadas, sem refazer)
- ci: c4539e3a172373648174db80b8e70f66d578769f verde
- `gh pr checks 1033` rc=0 no head: suíte 1/5 a 5/5 (python 3.12), bateria (passos, verificações longas, python 3.14, pareceres, espera parecer), instalação, teto de pulados, árvore já provada e catraca (conferência) verdes.
- teste do item: `python3 -m unittest tests.test_forge_testes` OK (10 testes, 4,9 s).
- mutantes: `bin/forge-mutante --processos 1 tests/mutantes/v048-forge-testes-nome-pontuado.json` em c4539e3a: M1 a M8 morreram (bin/forge-testes:450, 450, 462, 469, 469, 468, 468, 461); `--ids M8 tests/mutantes/v048-faixa-forge-testes.json`: M8 morreu (450).
- `bin/forge-mutante --cobertura --base 5beee0a5`: as linhas 450, 461, 468 e 469 cobertas por mutante declarado; nenhuma condição sem mutante.

## Leitura
- Comportamento: correto. O lookahead `(?=[A-Za-z_])` tira o ponto final de frase, e o `so_codigo` troca comentário e docstring por espaço sem mexer nas posições; string seguida de código (`"tests.test_a.C".split()`) e lista de comando seguem contando (test_o, test_p). O texto que o tokenize recusa (`TokenError`, `IndentationError`) volta inteiro, coberto pelo teste e pelo M3.
- Cache: `lru_cache` com o próprio texto como chave; arquivo mudado é outra chave, então não há resultado velho entre arquivos mudados (pedido do brief atendido).
- Custo do plano: não fica igual ao da base (A1). O `so_codigo` tokeniza todos os 287 textos de `tests/` (cerca de 6 MB) na primeira chamada do processo, inclusive os que nem citam o nome. O plano de um diff em módulo de teste sem regra no MAPA passa de ~2,6 s para ~7,5 s pela CLI (S1) e o `cita_o_nome` sozinho de 0,5 s para 7,5 s. Sonda de correção: buscar a regex no texto cru antes e só chamar `so_codigo` quando casa (o `so_codigo` só pode tirar casamentos, nunca criar) dá o mesmo conjunto em 0,59 s.
- O sintoma de origem (test_hooks no plano do test_pesos_teto) segue, agora por outro caminho: test_hooks entra por `VARRE_A_PASTA_DE_TESTES` (`varrem`), não pelo nome. Está fora do escopo deste item, que é o `cita_o_nome`; registro para quem fechar o E14.506.
- Guardas: 8 linhas de guarda mudadas, um mutante por linha (dois na 450, 468 e 469, um por troca), cada um morto por teste de comportamento do plano, sem ler a fonte.
- Teto H1: cerca de 30 linhas de código em `bin/forge-testes`, um comportamento.
- Commit: Conventional Commits em português, com a etapa; o fragmento `changelog.d/` está presente.

## Achados
- A1 (bloqueante) bin/forge-testes:450 · Custo do plano 3x o da base, contra o requisito do brief: so_codigo tokeniza todo texto de tests/ (6 MB) mesmo sem casar. Diff só em tests/test_pesos_teto.py: CLI 2,6 s na base, 7,5 s no head (S1). Sugestão: buscar a regex no texto cru e só chamar so_codigo se casar (sonda: 0,59 s, mesmo conjunto).
- A2 (recomendado) bin/forge-testes:333 · SEPARAM_INSTRUCAO entrou entre o comentário do IMPORTA (linha 332) e o IMPORTA; o comentário agora descreve a constante errada. Mover a constante e o comentário dela para antes da linha 332.

## Sondas
- S1 · cópia com 1 commit que só acrescenta '# sonda' a tests/test_pesos_teto.py; 'forge-testes --listar --base HEAD~1' com o bin da base e do head, 3 vezes cada · espera: tempo igual ao da base (brief E14.533) · obtido: base 2843/2697/2303 ms, head 8067/7093/7383 ms, mesmo plano dirigido

## Parecer
Reprovado. O comportamento está certo, os 8 mutantes morrem e o CI do head está verde, mas o custo do plano triplica (A1), contra o critério do brief de manter o custo da base. A correção é pequena: filtrar pelo texto cru antes de tokenizar. O A2 é só posição de comentário e não bloqueia.
