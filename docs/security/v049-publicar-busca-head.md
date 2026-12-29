---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-busca-head
commit: 62283f8876ccc5097a8d3a1e250709151fef8288
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049-publicar-busca-head (PR 1910, E1.4328)

- ci: 62283f8876ccc5097a8d3a1e250709151fef8288 verde

afrouxamento real: não. O único aceite novo é o do head que faltava na cópia, e ele passa pela mesma conferência de antes (`fora_de_parecer`); toda falha da busca segue recusando, sem nada gravado.

Escopo: o diff do PR sobre a base 6430cd18: `aceito_no_publicar` em `bin/forge-check`, os três arquivos de teste, as três specs de mutantes e o fragmento do changelog.

Gatilhos: controle da fábrica (publicação do parecer), comando externo com argumento vindo do parecer.

## Achados

## Sondas

## O que foi conferido
- **Aceite novo.** `bin/forge-check:4386` a `4395`: depois da busca, o head ausente recusa; o presente vai ao `fora_de_parecer`, que não mudou, como não mudou o `e_ancestral`. Prova: `test_head_trazido_passa_pela_mesma_conferencia` (código no meio, commit misto, aceite e merge recusados).
- **O que decide é o sha.** A conferência usa o sha que o `gh` devolveu, nunca a ponta trazida. Prova: `test_vale_o_sha_do_gh_e_nao_a_ponta_trazida`. Sha fora da forma ou inexistente não é aceito (sonda local).
- **Nome da branch.** Vai à busca como referência completa, então não é lido como opção, e não aparece na mensagem de recusa nem no comando sugerido. O `pr_aberto` já exige, antes da busca, um PR aberto com o nome igual. Prova: `test_branch_vai_como_ref_completa` e sonda local. Isso resolve o A1 do parecer `docs/security/v049-publicar-ancestral.md`.
- **Configuração.** A busca passa a usar a rede do usuário e do ambiente, que é o objetivo do PR. Os programas apontados pela configuração da cópia seguem sem rodar. Prova: `test_busca_nao_roda_programa_da_config_da_copia`. Um endereço desviado não muda o veredito, porque o sha decide.
- **Efeito na cópia.** Com um nome de branch válido, a busca não grava referência nem `FETCH_HEAD`, também com limpeza e espelhamento ligados na configuração da cópia (sonda local).
- **Prazo e cópia rasa.** O prazo vencido na busca vira recusa; a cópia rasa só troca o texto do motivo e continua recusando. Provas: `test_prazo_vencido_recusa_do_mesmo_modo` e `test_copia_rasa_recusa_sem_falar_em_historia_reescrita`.
- **Testes alterados.** As asserções trocadas em `tests/test_publicar_ancestral.py` e `tests/test_autoria_clone.py` seguem cobrando a recusa e o "nada publicado"; a da branch ficou mais exigente.
- **Modelo de ameaças** (documento local): os casos de abuso pedidos para esta mudança estão cobertos por teste ou por sonda.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado aqui: `tests/test_publicar_ancestral.py` (11 testes, OK) e sondas em repositórios temporários, sem rede. A suíte e a mutação são as do CI do head. Não verificado: a busca contra o servidor real, sem efeito no veredito, porque a falha dela recusa. O PR não toca segredo, dependência nem workflow.
