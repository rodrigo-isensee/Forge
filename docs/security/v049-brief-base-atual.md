---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-brief-base-atual
commit: fc43e68e74c4c7f3f1e6b1e3ecc256ee897a5217
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-19
---
# Review de segurança: v049 (E1.2983, BRIEF-BASE-ATUAL-CONFERIDO, PR 1602)

Escopo: `bin/forge-check` (controle protegido, classe C), 19 linhas: `base_local_atrasada` (`bin/forge-check:11592`) e a chamada no `montar_brief` (`bin/forge-check:12180`); 4 testes em `tests/test_forge.py` (`BaseShaDoBrief`, linhas 7310, 7324, 7330, 7337); duas specs em `tests/mutantes/v049-brief-base-atual.json` e `tests/mutantes/v049-brief-base-atual-2.json`. CI do PR verde no head fc43e68e (suíte 10/10, teto de pulados, árvore provada); `BaseShaDoBrief` rodado aqui: 10 testes, OK.

Afrouxamento real: não. A mudança só acrescenta uma recusa (rc 1, sem brief) antes do `Base-sha`; nenhum caminho antes recusado passa a ser aceito, e a função devolve só a recusa ou nada.

## Gatilhos
Gatilhos: controle protegido do Forge (bin/forge-check), chamada de rede nova (git ls-remote) no brief gerar

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido, com evidência:

- **Remoto lido:** `remoto_da_branch` (`bin/forge-check:9520`) roda `git ls-remote origin refs/heads/<base>` e só aceita a linha com o nome exato e sha de 40 hex (a guarda anterior contra o casamento pela cauda segue valendo). A `<base>` vem do `--base` do `brief gerar`, preso a `BASES_DO_FLUXO` (`bin/forge-check:13639`, `:2703`): não há injeção de ref nem de opção. O `origin` lido é o do repositório da base (a raiz de controle ou o repositório de código declarado), o mesmo que o `git fetch` sugerido usaria: nenhum destino novo de rede.
- **Ambiente do git:** `ls-remote` está em `GIT_REDE` (`bin/forge-check:605`): herda só as `GIT_CONFIG_*` do ambiente, com `GIT_NEUTRO` (fsmonitor e hooks zerados) e limite de 5 s; o tempo esgotado é capturado e vira "não conferido". Uma config local hostil do repositório de código já executaria em qualquer chamada git anterior do gerar: a fronteira não muda.
- **Falha aberta sem rede (`bin/forge-check:11600`):** deliberada e só no aviso em stderr; o `Base-sha` sai do último fetch, que é o comportamento anterior. Não há atacante com ganho: quem tira a rede é o próprio operador, e a conferência protege a coerência do brief, não uma fronteira de confiança. Provado por `test_sem_rede_avisa_e_grava_o_do_ultimo_fetch` (rc 0, aviso, `Base-sha` do último fetch).
- **Falha fechada com remoto lido (`bin/forge-check:11603`):** remoto diferente do local ou base apagada no remoto recusa com rc 1 e manda `git fetch`; provado por `test_origin_local_sem_fetch_recusa_e_com_fetch_grava_a_ponta` (recusa, e depois do fetch grava a ponta) e `test_base_apagada_no_remoto_recusa`.
- **Repositório de código fora:** com a base por `refs/heads/` (sem remoto) ou sem a ref local, retorna antes do `ls-remote`; provado por `test_base_por_refs_heads_nao_compara_com_o_remoto` e pelo teste anterior `test_sem_origin_vira_preencher` (mutante na guarda `bin/forge-check:11597` em `tests/mutantes/v049-brief-base-atual.json`).
- **Saída:** a base sai por `caminho_impresso` e os shas truncados a 7; nada de segredo nem de URL do remoto (credencial embutida na URL não é impressa).
- **Mutantes:** as duas specs cobrem a chamada, o retorno da recusa, as duas guardas de saída antecipada, o aviso sem rede, a comparação e o texto da recusa; cada um aponta para um teste que o mata.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática do diff e dos auxiliares, unittest da classe `BaseShaDoBrief` local e o CI do PR; nenhuma varredura de segredo ou SAST se aplica a 19 linhas sem dependência nova.
