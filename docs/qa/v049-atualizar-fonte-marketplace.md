---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-fonte-marketplace
commit: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049 atualizar-fonte-marketplace (E1.2797, PR 1588, primeira rodada)

- ci: 5cc1a74ff3f0cc72fb4b9f6f849b8fc8fad76cba verde

Comentário: `gh pr checks 1588` no head: tudo verde (suíte 10/10 em python 3.12, instalação, teto de pulados, mutação das 4 specs do diff, catraca e conferência); só `bateria (espera parecer)` pendente, que espera este parecer. Afrouxamento real: não (os dois JSON de mutante só atualizam o `de` ao texto novo da linha do MAPA, o `para` mantém a mesma troca; nenhum teste foi removido ou enfraquecido; o forge-init passa a recusar mais, não menos).

## Achados
- A1 (recomendado) bin/forge-init:117 · a gravação com O_NOFOLLOW (defesa contra troca do arquivo por link depois da checagem da linha 98) não tem mutante nem teste próprio: remover o flag não derruba nada. Declare um mutante ou registre a linha como defesa em profundidade.

## Critério → teste → resultado
Critérios do pedido (E1.2779, V4 da lista de ataques, sem especificação de UX nem contrato de API).

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Plugin do escopo do usuário já na versão alvo: não readiciona a marketplace (V4.4) | `test_plugin_do_usuario_ja_na_versao_nao_readiciona_a_marketplace` | versão igual ao alvo | passou |
| A versão "certa" vem só do escopo do usuário, nunca do `.forge/versao` do projeto (V4.4) | `test_versao_do_forge_versao_do_projeto_nao_prova_nada`, `test_so_o_escopo_do_usuario_conta` | escopo de projeto com versão alta não conta | passou |
| Só o par equivalente é igual: github repo X e git https X.git; prefixo, caixa, host parecido, barra no fim, ref, autoUpdate e tipo url são diferentes (V4.2) | `test_tabela_de_pares_so_o_equivalente_e_igual`, `test_ref_ausente_vale_main_e_o_campo_e_ref` | 13 pares nos dois sentidos | passou |
| Fonte que não dá para decidir nunca iguala nada (V4.2) | `test_partes_da_fonte_recusa_o_que_nao_da_para_decidir`, `test_duas_fontes_indecidiveis_nao_sao_a_mesma_fonte` | não objeto, tipo errado, http, sem dono, 3 níveis, ref não texto, dois None | passou |
| A fonte do projeto nunca é copiada nem usada; a nota é só leitura (V4.1) | `test_nota_do_projeto_so_fala_quando_os_dois_lados_declaram`, `test_nota_do_projeto_distingue_mesma_fonte_de_outra`, `test_mensagem_traz_o_comando_unico_com_a_fonte_fixada_e_nao_escreve_o_settings` | settings do usuário byte a byte igual; zero `marketplace add` | passou |
| forge-init recusa settings que é link simbólico (V4.3) | `test_forge_init_recusa_settings_que_e_link_simbolico` | destino do link intacto | passou |
| Mensagem com comando único da fonte fixada, forma git com .git (V4.6) | mesmo teste da mensagem | comando exato | passou |
| Usuário com e sem `ref` contra o modelo do projeto (V4.7) | `test_usuario_com_e_sem_ref_contra_o_modelo_do_projeto` | sem ref, main, tag | passou |
| Fluxo antigo segue (fonte declarada diferente para antes de mexer; fonte exata segue) | os 8 testes das classes `DeclaradaNoUsuario` e `DeclaradaNaConfiguracaoGerenciada` | develop local não avança | passou |
| V4.5 (FORGE_REPO_URL) | fora do escopo declarado do PR | n/a | fora de escopo |

## Provas à mão
- Vermelho antes do verde: `bin/forge-testes --vermelho 549cf8cfe16f6215497be3a4ca395493dbf32d42 --modulos test_forge_atualizar_extra_marketplaces`, saída: `vermelho: base=549cf8cfe16f head=5cc1a74ff3f0 módulos=test_forge_atualizar_extra_marketplaces (restrito por --modulos)`; `contagem: não prova (passa na base)=9; prova (API ausente)=8; prova (asserção)=3`. Os 3 de asserção (link simbólico, mensagem, plugin já na versão) caem na base e passam no head. Os 9 que passam na base são os do fluxo antigo (regressão que deve seguir verde) e o de V4.4 negativo.
- Cobertura de mutante: `bin/forge-mutante --cobertura --base 549cf8cfe16f6215497be3a4ca395493dbf32d42`: todas as guardas de `bin/forge-atualizar` (:160 a :206, :439, :490) e `bin/forge-init:100` saem `coberta`; sai só `texto sem mutante` em `bin/forge-init:95` (import) e `:117` (A1).
- Mutantes: a rodada local de `bin/forge-mutante` das duas specs (v049-atualizar-fonte-marketplace.json e -2.json) ficou sem veredito aqui: o semáforo da máquina recusou duas vezes (load1/nproc 1.00 acima do teto 0.75, carga de outros agentes; nada foi executado). O veredito vem do CI do mesmo head: jobs `mutação (specs do diff)` das specs v049-atualizar-fonte-marketplace.json e -2.json, de v0475-ci-custo-2.json e de varredura-divida-3.json, todos pass no run 50297268796 (head 5cc1a74f, conferido por `gh run view`).
- Janela de carga: leitura do cgroup no fim da rodada: `cpu.stat` com `nr_periods 815233`, `nr_throttled 242914` (host sob carga, daí a recusa do semáforo); não há E2E de navegador nem medição de velocidade neste item, então a janela não condiciona o veredito.
- Sem E2E, acessibilidade nem contrato de API: ferramenta de linha de comando; nada pulado.
