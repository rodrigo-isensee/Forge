---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-git-objetos-vazios
commit: 56596b739fc50c0413fe7e4cf274e633c33af0fb
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (PR 1108, E14.1169, revalidação da volta 1)

Delta lido por `forge-check parecer delta docs/reviews/v048-git-objetos-vazios.md` (`87283f6a..56596b73`), no domínio: `bin/forge_versoes.py`, `hooks/conformidade.py`, `tests/sem_claude_ancestral.py`, `tests/test_doutor_objetos_vazios.py` e as specs `v0434-integracao-2.json`, `v046-conformidade-caminho-git-4.json`, `v046-conformidade-caminho-git-5.json`, `v048-git-objetos-vazios-2.json`. Nada fora do delta foi relido.

- ci: 56596b739fc50c0413fe7e4cf274e633c33af0fb verde

CI do `Revisar-sha` lido por `gh api .../commits/56596b73/check-runs`: suíte 1-10/10, bateria (passos, python 3.14, verificações longas, espera parecer, pareceres), instalação, teto de pulados e árvore já provada em `success`; `catraca` em `failure` (espera o rótulo, fora da conta pelo G3). Não rerrodei a suíte.

À mão: `python3 -m unittest tests.test_doutor_objetos_vazios tests.test_hook_git_comum` (16 testes, OK); `bin/forge-mutante --processos 1`: OV-M10 a OV-M14, G23, G24, G31, G32 e Q32 mortos; `bin/forge-mutante --cobertura --base 87283f6a`: as 5 linhas de guarda do delta cobertas.

## Achados
- A4 (recomendado) bin/forge_versoes.py:554 · o pid 1 `bwrap` vale para todos os usos de `dentro_do_claude` (atualizar, voltar-versao, sugerir --fila, sempre-atual, limpeza do cache, objetos vazios): o dono num terminal Flatpak passa a ser recusado com "rode no seu terminal". Dizer o caso na mensagem de recusa.

## Parecer
Aprovado.

A1 (rodada anterior) · resolvido. `hooks/conformidade.py:2177-2184` e `:2229` comparam com a tupla (texto da regra `.git/`, `OBJETO_DO_GIT`); o `OBJETO_DO_GIT` só sai de `caminho_barrado` quando a entrada é `c == ".git/"` (`:1915`), então a tupla é a regra genérica e nada mais, e as específicas (`config`, `hooks/`, `forge/`) seguem barrando (G23, G24, G31, G32 realinhados e mortos). O teste `test_ln_lendo_objeto_pelo_rev_parse_segue_livre` (`tests/test_doutor_objetos_vazios.py:74`) fixa a S1 da 1.ª rodada, com o objeto e com o curinga; OV-M10 e OV-M11 provam que a comparação só pelo texto antigo o deixa vermelho. A liberação em si (link físico para objeto ser escrita, não leitura) é o A2 da segurança, igual na base, e fica com ela.

A2 e A3 (rodada anterior) · resolvidos: o rótulo do Q32 traz a linha 594 e o texto atual, e o `tests.test_doutor_objetos_vazios` entrou nos testes; o Q32 agora morre.

`bin/forge_versoes.py` (fora da lista do brief do autor) · necessário: é a correção do A1 da segurança (no sandbox o pid 1 é `bwrap` e o `claude` fica fora do namespace, então o "só pelo dono" caía com `env -u` e um pty). O desenho é simples e falha para o lado seguro: `bwrap` entra na lista de nomes de ancestral e o pid 1 é lido à parte, porque a subida para quando o `/proc` de um pai não abre (OV-M12, OV-M13). A docstring declara o limite (dissuasão, não fronteira). O custo é o A4: o mesmo sinal recusa o dono que usa um terminal dentro de `bwrap`; recomendado, porque recusa (não libera) e o caminho comum do dono (terminal do devcontainer ou do sistema) não tem `bwrap` acima.

`tests/sem_claude_ancestral.py:63` · necessário pelo mesmo motivo: o lançador dos testes já cortava a ascendência acima do teste; o pid 1 `bwrap` fica acima dele e faria os testes que esperam "fora do Claude" falharem rodados no sandbox. OV-M14 prova o corte com um `forge_versoes` falso. O teste sem mock (`test_ancestral_bwrap_sem_as_variaveis_conta_como_dentro`) só distingue no CI (no sandbox o pid 1 já é `bwrap`); o OV-M12 morre também pelo teste com a tabela de processos, então a linha fica provada.

Tamanho do delta: cerca de 10 linhas de código, dentro do H1, o mesmo comportamento.
