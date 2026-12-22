---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-seco
commit: e9326ba0bd0e32afaef3ae08438b03391b6eb5e7
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049 (E1.3307, PR 1653, revalidação da volta 1 de `forge-copia deps --selar --seco`)

Segunda rodada, no head e9326ba0bd0e32afaef3ae08438b03391b6eb5e7. A rodada anterior (commit 19b456e, reprovada por A1 a A4) está no git. Li só o delta `forge-check parecer delta` (19b456e..e9326ba): no domínio, `bin/forge-copia` (`raiz_do_projeto`, `raiz`, `fora_da_copia`, `abrir_sem_link`, `conferir_espera`, `selar`, `livres_no_sandbox`, `cruza_o_sandbox`); os testes e as specs de mutantes ficam fora do domínio e serviram só de referência.

## Gatilhos
Gatilhos: controle do Forge (classe C), comando que roda fora do sandbox, leitura de pasta que o agente no sandbox escreve (`deps-espera`), link simbólico e corrida no sistema de arquivos, saída que decide uma promoção.

## Detalhe dos achados
Estado dos achados anteriores. As sondas S1 a S5 da rodada anterior foram rodadas de novo no head, e as cinco deixaram de reproduzir.
- **A1 (fechado).** `bin/forge-copia:761`, `:798` e `:799` imprimem com `!r` o nome do link, a mensagem do erro e o nome da espera fora do formato. O nome válido é só hex. Nas sondas S1 e S2, o LF e o ESC saem escapados numa linha `recusaria` só. Sonda nova: um FIFO `a<LF>recusaria<ESC>[2K` na pasta do modelo cai no ramo `ilegível`, e a saída tem uma linha, sem ESC. O `repr` também escapa os caracteres Unicode não imprimíveis (U+2028, U+202E). As outras mensagens de `conferir_espera` usam só nomes da stack. Teste: `test_nome_com_controle_sai_escapado`.
- **A2 (fechado).** `bin/forge-copia:682` segue os links da `lista` (`:758`), que é a árvore lida pelo fd e não o JSON. Assim, o `..` depois de um link sobe a partir do alvo dele, como no kernel. O link absoluto no meio do caminho é recusado, e o laço também (teto de 40 saltos por resolução). A função não faz chamada ao sistema de arquivos, então não há corrida entre um salto e outro. A troca da árvore depois do walk é o caso do A5, sem ganho no modo seco. Sondas novas, todas `recusaria`: cadeia de 40 links até `.` seguida de `../../../..` (o realpath sai 3 níveis acima da cópia); cadeia de 41; laço `la -> lb -> la`; `sub/up -> ..` encadeado. Com 40 saltos que ficam dentro, mas o caminho estoura o limite do kernel, a resposta é recusa, o lado seguro. Teste: `test_link_que_passa_por_outro_link_e_resolvido`.
- **A3 (fechado no `selar`).** `bin/forge-copia:777` tira a pasta das cópias do `topo` lido pelo git blindado e a passa a `cruza_o_sandbox`. Na sonda S4 refeita, o `git` falso no PATH não roda. Teste: `test_nao_roda_programa_do_path`, agora com o `git`.
- **A4 (fechado).** `bin/forge-copia:705` abre nível a nível por fd sem seguir link, e o primeiro nível vem do realpath do `topo`. Na sonda S5 refeita, `.forge` como link dá `recusaria deps-espera` com rc 1. Teste: `test_nivel_forge_do_projeto_como_link_recusa`.
- **A5 (fora deste PR).** Foi para as ideias, como permite o `não explorável` (no modo seco, nada é promovido). Continua pré-requisito do P2c.

Fora do delta, vira cartão e não bloqueia: no modo `base`, `cruza_o_sandbox(topo)` (`bin/forge-copia:1614`) ainda chega a `raiz()` sem `topo` e roda `git rev-parse` pelo PATH herdado, fora do sandbox. A sonda mostrou a chamada `['git', 'rev-parse', '--show-toplevel']`. O defeito já existia na base, e o autor o registrou nos Riscos do PR. Severidade baixa: o caminho de ataque exige, no PATH do dono, uma pasta gravável pelo agente antes de `/usr/bin`. Correção mínima: `cruza_o_sandbox(topo, copias=raiz(topo))` e o `git` falso no teste do `base`. Esforço P. Dono: tech-lead.

Execução: `python3 -m unittest tests.test_forge_copia_deps` na cópia do head deu 62 testes, OK. As sondas estão no scratchpad da sessão (`seg-1653/sondas_1653.py` e `v049-seguranca/sondas2_1653.py`).

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo. Os da rodada anterior seguem no escopo da D2. Limite que fica para o P2c: `fora_da_copia` trata como texto o que está fora da pasta do modelo, e o mesmo vale para um sistema de arquivos sem distinção de maiúsculas. Quando o P2c for escrever, a confirmação deve sair do caminho real, pelo fd. Ferramentas: revisão estática manual, a suíte do arquivo e as sondas. `gitleaks`, `semgrep`, `osv-scanner`, `zizmor` e `actionlint` não estão no ambiente (lacuna); o diff não toca workflow nem dependência.
