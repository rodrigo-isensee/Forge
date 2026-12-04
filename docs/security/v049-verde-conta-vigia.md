---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-verde-conta-vigia
commit: 62e6c7665d5bc401511b7b94af8582c7ba9c5ab9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049, corte V1 do VERDE-CONTA-OBRIGATORIO-AUSENTE (PR 1165)

Gatilhos: controles-do-forge (bin/forge-vigiar-ci, veredito de CI lido pelo Jarvis e pelo conferente), ci-cd (leitura das regras da branch de destino).

Escopo: o diff `9b5679d6..62e6c766` (`bin/forge-vigiar-ci`, `tests/test_vigiar_ci.py`, `skills/esperar-estado/envio-longo.md`, as specs de mutantes e o fragmento), contra os ataques A1 a A6 de `docs/arquitetura/verde-conta-desenho-0312.md` seção 1, coluna do vigia. A pergunta: por qual caminho um exigido que não rodou ainda conta como verde.

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:86 · não explorável: só admin cria regras. O ruleset é lido só na 1.ª página (`per_page=100`): com 100 regras ativas a 2.ª não é lida e o `required_status_checks` dela some calado (sonda: 100 regras `deletion` dão `set()`). Correção: página cheia (100 itens) conta como não lida, ou ler todas as páginas.
- A2 (recomendado) bin/forge-vigiar-ci:190 · não explorável: só admin esvazia o ruleset da develop, e o pr e o fechar guardam o piso. O desenho (seção 2) soma o piso `CHECKS_EXIGIDOS_DO_FORGE` no Forge; o vigia não soma: ruleset vazio dá `fim=verde` sem `bateria` nem `catraca` (sonda). Correção: somar o piso quando o alvo é o Forge.

## Sondas

## Detalhe dos achados
Ataques A1 a A6 (sonda local `veredito`/`exigidos_do_destino` com `gh_api` trocado, sem rede, e a suíte do módulo):
- A1, job removido: exigido ausente sem variante de espera devolve `None` (segue esperando, nunca verde). Teste: `test_exigido_do_ruleset_ausente_segura_a_espera`, `test_rollup_sem_os_exigidos_segue_esperando`. Fechado.
- A2, job renomeado para `bateria (espera parecer)`: `fim=espera: bateria (espera parecer)`, rc 3 (`bin/forge-vigiar-ci:152`). Teste: `test_nome_de_espera_fixo_no_job_nao_e_verde`, `test_espera_de_parecer_sem_o_exigido_sai_espera_rc3`, `test_nome_de_espera_pendente_nao_segura_a_espera`. Fechado.
- A3, gatilho filtrado: ausente segue esperando; exigido em `SKIPPED`, `NEUTRAL` ou com conclusão vazia sai `fim=vermelho: bateria (<conclusão>)` (`:159`), inclusive com um `bateria` em SUCCESS duplicado ao lado. Teste: `test_exigido_em_skipped_ou_neutral_e_vermelho`. Fechado.
- A4, regras sem rede: `gh` ausente ou timeout (`:59`), rc diferente de 0, corpo que não é lista, regra sem `type` ou `required_status_checks` fora da forma devolvem `None` e o `main` sai `fim=erro`, rc 2 (`:185-189`). Destino fora de `DESTINO` não chama o `gh`. Teste: `test_regras_sem_rede_sai_erro_2`, `test_regras_404_ou_fora_da_forma_sai_erro_2`, `test_destino_fora_da_forma_sai_erro_2_sem_ler_as_regras`. Fechado, com a ressalva da paginação (A1 acima).
- A5, PR não lido: já fechava (`fim=erro`, rc 2); o diff não muda `ler_pr` além do campo `baseRefName`. Teste: `test_gh_que_falha_ou_resposta_ilegivel_sai_com_2`, `test_sem_gh_no_path_sai_com_2`. Fechado.
- A6, sufixo de matriz: `bateria (python 3.14)` e `bateria (passos)` sem `bateria` seguem esperando (igualdade exata; a variante de espera só casa o sufixo fixo de `ESPERA`). Teste: `test_sufixo_de_matriz_nao_cobre_o_exigido`. Fechado.

Falha fechada sem rede: toda leitura das regras que não é lista positiva vira `fim=erro`; a única tolerância é a proteção clássica em 403/404 que não é `Branch not protected` (`:101`), que avisa em stderr e segue com o ruleset e o `--exige`. É a recomendação D-a do desenho, ainda sem decisão do dono no pedido; no Forge a proteção responde `Branch not protected` (lido ao vivo), então não há efeito aqui. O nome do destino vem do `baseRefName` do GitHub (nome de ref, sem `..`) e passa por `DESTINO` antes de entrar no caminho da API; a mensagem do erro sai escapada e cortada em 120 caracteres.

R-CUSTO: conforme. Duas leituras REST (`gh api` do ruleset e da proteção), uma vez por execução; nenhum workflow tocado, nenhum run novo. Os testes casam o `gh` falso pelo comando inteiro e limpam o ambiente.

A1, severidade baixa, esforço P, dono: tech-lead. A2, severidade baixa, esforço P, dono: tech-lead; o desenho pede o piso "nos três lugares" e o V1 trocou o padrão `bateria`/`catraca` pelo ruleset sem ele. Os dois ficam como cartão, por não terem caminho de ataque sem admin. Para o QA, fora do meu domínio: o teste `test_regras_lidas_uma_vez_por_execucao` do desenho não está na suíte (o código lê uma vez, `:185`).

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head `62e6c766` (`gh pr checks 1165`): todos os jobs que rodam no `pull_request` em pass (as 10 partes da suíte, `bateria (passos)`, `(pareceres)`, `(python 3.14)`, `(verificações longas)`, `(espera parecer)`, `instalação (python 3.14)`, `teto de pulados`, `catraca`, `catraca (conferência)`); os pulados são os jobs só de push na develop; o pendente é o status `bateria (espera parecer)` que espera os pareceres. Rodei só `tests.test_vigiar_ci` (35 testes, OK) e a sonda local dos ataques. `bin/forge-mutante` com as 3 specs do item (carga abaixo de 8): os 19 mutantes morreram (M3, M8, M17 e M19 por erro do teste, não por asserção; é do QA). Ferramentas: leitura do diff e sonda local; `gitleaks`, `zizmor` e afins não se aplicam (o delta não traz segredo nem workflow).
