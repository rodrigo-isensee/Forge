---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-selar-limpa-espera
commit: dced07076f35102fde23e8419351ac94ba36ae53
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (E1.3457, PR 1679, o `deps --selar` apaga a espera recusada ou repetida)

- ci: dced07076f35102fde23e8419351ac94ba36ae53 verde

Aprovado. Nenhum dos ataques pedidos apaga algo fora da casa do projeto. Os três achados são perda de cache ou de aviso, sem ganho a um atacante.

**Afrouxamento real: não.** Nada que era recusado passa a ser promovido, e as guardas de conferência, link e âncora são as mesmas. Os cinco testes de `Promover` que mudaram trocam só o destino da espera já recusada, como pede a P4.1 do desenho. O PR está com o rótulo `afrouxa-regra` desde 23/12 15h31 UTC, embora o corpo diga que não se aplica; o rótulo não muda este parecer.

## Gatilhos
Gatilhos: controle do Forge (classe C), remoção de arquivos por comando que roda fora do sandbox, em pasta que o agente escreve.

## Achados
- A1 (recomendado) bin/forge-copia:477 · não explorável: a subpasta que não abre por erro de sistema some da lista, a recusa sai como "não bate" e a espera íntegra é apagada (reproduzido com EMFILE, EACCES e EIO simulados). Correção: subir o OSError da subpasta, para a espera ficar.
- A2 (recomendado) bin/forge-copia:884 · não explorável: se o apagar para no meio depois de tirar o registro.json, a rodada seguinte toma o resto por espera em escrita e não diz nada (reproduzido: 4000 níveis, 256 descritores). Correção: apagar o registro.json por último, ou cobrir o resto no prazo de 1 h.
- A3 (recomendado) bin/forge-copia:807 · não explorável: a vigente sem `modelo.conferencia` (ou `ausentes`, :825) para o lockfile recusa por falta de declaração, não pelo conteúdo, e a espera íntegra é apagada (reproduzido sem `conferencia`). Correção: esses dois motivos não apagam.

## Sondas

## Detalhe dos achados
Ataques pedidos:
- **Link dentro da espera, fechado:** `test_link_nao_e_seguido`; na sonda, a subpasta virou link depois da conferência, a espera saiu e a pasta de fora ficou intacta.
- **Link no lugar da espera, fechado:** antes da conferência, a abertura sem seguir link (`bin/forge-copia:787`) dá erro de sistema e nada sai. Trocada depois da conferência, a remoção recusou o link, disse `não consegui apagar`, e a pasta de fora ficou intacta.
- **`deps-espera` trocada no meio, fechado:** a remoção vai pelo descritor já aberto (`:884`, `:992`); `test_pasta_das_esperas_trocada_por_link_no_meio`.
- **Espera trocada por outra pasta real no meio:** a pasta nova é apagada no lugar da conferida (reproduzido). Não é achado: quem troca precisa mover a pasta para dentro de `deps-espera`, e o mesmo resultado sai sem corrida, com um registro inválido nela. Só alcança o que o agente já consegue tirar do lugar.
- **Espera de outro projeto, fechado:** a rodada só abre a casa do próprio projeto e a pasta de âncoras dela; `test_rodada_num_projeto_nao_apaga_a_espera_do_outro`.
- **Espera em escrita, fechado:** o `registro.json` é o último a ser gravado, por troca de nome; sem ele a espera fica (`:984`). Sonda com `registro.json.novo` no lugar: ficou.
- **`--seco` que apaga, fechado:** o ramo do `--seco` não chama a remoção (`:992`); a fotografia de caminhos, modos, datas e bytes ficou igual em `test_seco_diz_o_que_apagaria_e_nao_escreve` e na sonda.
- **Árvore funda, fechado:** com 4000 níveis e 256 descritores, a rodada seguiu e saiu com 0; `test_arvore_funda_de_verdade_nao_para_as_outras`. O que sobra é o A2.

Caso declarado pelo autor (A1): **não é explorável e não perde trabalho.**
- **Quem poderia usar:** o agente que escreve em `deps-espera` já pode apagar a espera. O erro de sistema do processo de fora do sandbox não lhe dá alcance novo.
- **O que se perde:** a espera é um clone da instalação; a original fica na cópia, e o custo é instalar de novo. Hoje a criação automática está desligada (`ESPERA_AUTOMATICA = False`, `:670`).
- **Por que ainda precisa de correção:** a P4.1 manda ficar a espera com erro de sistema, e este caso escapa por chegar como texto de recusa. É desvio de requisito, e o review (E1.3456) já o bloqueia por isso; na segurança fica recomendado, porque não há caminho de ataque.

Severidade, esforço e dono: A1 baixa, P; A2 informativa, P; A3 informativa, P. Dono dos três: tech-lead. O A2 cabe na fatia dos prazos e das sobras, que o PR deixa de fora.

Repetida com o modelo alterado e a âncora no lugar: as esperas boas também saem (reproduzido). O desenho já aceita que a chave fique presa nesse caso; a cópia instala a própria.

Execução: `python3 -m unittest tests.test_forge_copia_deps` no head deu 117 testes, OK. As sondas rodaram em pasta temporária com HOME próprio. As trocas no meio e os erros de sistema do A1 foram simulados por gancho no processo, sem corrida real. A suíte, a instalação e as três specs de mutação do diff estão verdes no CI do head (`gh pr checks 1679`); só a `bateria` está pendente, à espera dos pareceres.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo. Ferramentas: revisão estática manual, os testes do arquivo e as sondas. Faltam no ambiente `gitleaks`, `semgrep`, `osv-scanner`, `zizmor` e `actionlint`; o diff não toca workflow nem dependência.
