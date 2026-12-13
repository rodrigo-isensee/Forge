---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-clone-recem
commit: acaf095a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (PR 1378, E1.1264)

Escopo: diff `96a99532..acaf095a` (`hooks/_comum.py`, `tests/test_pr_hook_prazo.py`, `tests/apoio_volta_unica.py`, mutantes, prova de custo, fragmento do changelog). Afrouxa o prazo de uma trava: o vencimento de 3 s rearma uma vez até o teto de 7,5 s quando a CPU dos filhos colhidos (`os.times()[2:4]`) desde a partida do `executar` é pelo menos metade da parede.

## Gatilhos
Gatilhos: controle do Forge (hook `_comum.py`, vigia de prazo fail-closed), afrouxamento de trava.

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Ataques do brief, um por um:

- **Git lento de propósito ganhando 7,5 s:** ganha no máximo o teto e recusa nele. O rearme só ocorre com `hook.prazo_s < teto` e grava `hook.prazo_s = teto` (`hooks/_comum.py:3087-3089`), então o segundo vencimento cai em `raise PrazoVencido()` (`hooks/_comum.py:3091`). O teto conta de `inicio`, que já desconta a idade do processo (`hooks/_comum.py:3089`), e é `teto_do_prazo()` = o mesmo máximo de `prazo_da_decisao` (`hooks/_comum.py:2905`): não abre prazo novo além do que o `gh pr merge` e a carga já tinham. O teto mais os dois vigias de sessão continua dentro do `timeout` de 10 s do `hooks/hooks.json` (teste existente `test_ataque_teto_cabe_no_timeout_do_hooks_json_com_folga`, `tests/test_pr_hook_prazo.py:415`). Provas: `test_ataque_prazo_maior_nao_vira_brecha_o_estouro_recusa_no_teto` (`:713`) e `test_ataque_o_teto_nao_some` (`:761`: carga no teto, merge, carga em 6 s e idade do processo).
- **CPU dos filhos inflada pelo agente:** possível. Sonda local: um neto que gira 1 s e é colhido pelo filho entra no `os.times()[2:4]` do pai (`neto_cpu=0.59 parede=2.01` no sandbox). Então o agente que controla o que o `git` executa (configuração de um repositório fora da pasta protegida) pode cumprir a metade da parede. Ganho: só atraso até 7,5 s, e a decisão que roda nesse tempo é a mesma decisão completa; o estouro recusa. Sem caminho de ataque que libere o que a trava barra, então não é vulnerabilidade (proporcionalidade). A CPU de antes do `executar` não conta (`hooks/_comum.py:3081`; `test_ataque_a_cpu_de_antes_do_executar_nao_alonga`, `:748`), e a CPU do próprio hook (texto longo na busca do `re`) não alonga (`test_ataque_cpu_do_proprio_hook_nao_alonga`, `:739`).
- **Marca, mtime ou variável de ambiente alongando o prazo:** o critério lê só `os.times` e o relógio; nenhuma leitura de arquivo nem de `os.environ` no tratador (`hooks/_comum.py:3084-3091`). Prova: `test_ataque_dado_forjavel_nao_alonga` (`:725`: marca na pasta, mtime do `.git` agora, três variáveis forjadas, CPU 0 recusa em 3 s).
- **Fail-closed no teto e no tratador:** `PrazoVencido` é `BaseException` e sai pelo `except PrazoVencido` para `prazo_vencido` como antes; o `finally` do `vigia_de_prazo` desarma e restaura o tratador anterior antes do registro (`hooks/_comum.py:2961` em diante), e os vigias de sessão seguem com o `_vencer` padrão. O limiar exato (0,5 rearma, 0,49 recusa) está em `test_limiar_metade_da_parede` (`:704`).

Observação sem achado: a partida do `executar` é medida antes do `sys.stdin.read()` (`hooks/_comum.py:3081`); a espera da entrada só soma parede, o que puxa para recusar, não para alongar.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: CI do head acaf095a verde (run 48463405070, as 10 partes, bateria, instalação e teto de pulados); rodei localmente só `tests.test_pr_hook_prazo.PrazoDoGitFrio` (7 testes, OK) e a sonda do `os.times` com neto. Revisão estática; sem varredor externo (não se aplica a um hook sem dependência nova).
