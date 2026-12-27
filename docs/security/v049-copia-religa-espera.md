---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-religa-espera
commit: d8848427f9af5e009a4b6269f16b0a918468edbe
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049 (E1.4073, PR 1831)

- ci: d8848427f9af5e009a4b6269f16b0a918468edbe verde

Aprovado, sem bloqueante. A espera volta a nascer sozinha, mas nada passa a valer como modelo sem a conferência e a âncora. **O PR não afrouxa controle.**

Lido: o diff `cf726a3ff..d8848427f` inteiro e o que ele toca em `bin/forge-copia` e `scripts/jarvis` (`promover_esperas`).

## Gatilhos
Gatilhos: controle do Forge, remoção de arquivo fora do sandbox, dependência de terceiros reaproveitada entre cópias.

## Achados

## Sondas

## Detalhe dos achados
### Sondas por linha
Rodadas no head, com a ferramenta real em repositórios temporários e o clone de blocos simulado dos testes.

| Linha | Entrada | Obtido |
|---|---|---|
| A3.1 | sobra `.manifesto.novo` truncada, ao lado de uma espera íntegra | a prévia diz que promoveria e deixa a sobra; a rodada tira a sobra e promove |
| A3.1 | a mesma sobra, com a trava em outra rodada | sai 2; a sobra fica (`:1121` só roda com a trava) |
| A3.2 | morte entre os dois rename e modelo adulterado em seguida | a rodada tira modelo e sobra; nenhum vira âncora; a espera seguinte promove o conteúdo íntegro |
| A3.3 | só a âncora; só o modelo | a espera nasce nos dois; só com a âncora, a chave promove; só com o modelo, a rodada recusa, e nada é ancorado |
| A3.4 | `.gitignore` de `deps-espera` como link | sai 0, sem espera, alvo intacto |
| A3.4 | estado do git do projeto com espera e com modelo | nada aparece (`test_a3_4_espera_e_modelo_ficam_fora_do_git_do_projeto`) |
| A3.5 | lockfile sem e com conferência declarada | não é promovível; é promovível (`:634`) |
| A3.6 | `deps`, `deps-espera`, o modelo pela metade e a sobra como link | recusa, ou sai só o nome do link; o arquivo de fora fica |
| A3.7 | duas cópias ao mesmo tempo, 4 voltas | uma ou duas esperas; sempre um modelo e nenhuma sobra |
| A3.8 | troca depois do manifesto; entre a conferência e o rename; depois da âncora | recusada e apagada; nos outros dois casos, a cópia recusa o modelo e instala a própria |
| A3.9 | clone de blocos que falha | sai 0, a própria instalada, sem resto |

### Os três testes que a catraca aponta
Nenhum abre caminho. A `.manifesto.novo` só existe na pasta das âncoras, fora do alcance do sandbox, e some com a trava na mão.
- `test_p2_8_morte_depois_da_ancora_nova`: antes exigia a recusa. Agora troca o conteúdo da sobra e exige que a âncora seja a lista da conferência desta rodada, que é a proteção de fato.
- `test_destino_que_e_link_nao_e_seguido`: a sobra que é link sai pelo nome (`:998`), a gravação nova segue com `O_EXCL` e `O_NOFOLLOW` (`:609`), e a pasta de fora continua vazia.
- `test_novo_preso_deixa_a_ancora_e_o_seco_diz_igual`, hoje `test_novo_preso_sai_e_a_ancora_orfa_da_lugar`: a âncora sem modelo ainda só dá lugar à mesma árvore (`conferir_orfa`, `:956`, sem mudança).

Os outros valores trocados listados no corpo do PR seguem o mesmo critério: muda quem trava a chave, não quem ganha confiança. As specs antigas de mutação acompanham a linha nova. O rótulo da catraca é decisão à parte, e não o pus.

### Queda entre os dois rename, ao trocar âncora sem modelo
Confirmo o que o autor escreveu no corpo do PR. Ficam o modelo novo e a âncora velha, e a sobra sai na rodada seguinte. Como a âncora não bate com o modelo, cada cópia o recusa e instala a própria. O efeito é de disponibilidade, igual ao de antes do PR, e não há modelo falso aceito. Apagar o modelo devolve a chave: a espera seguinte promoveu.

### Limites
- Execução: `tests.test_forge_copia_deps` no head, 164 testes, OK. Suíte, instalação e as seis specs de mutação do diff verdes no CI do head; `catraca` está vermelha pelos três testes acima e espera o rótulo; `bateria` espera o parecer.
- Não verificado: clone de blocos real e promoção num projeto real, fora do sandbox.
- Observações de disponibilidade, sem ganho para atacante, foram a quem pediu a revisão, no relatório.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum novo; vale a D2 de 14/12, e as sondas da A3.8 não acharam o que a reabriria. Ferramentas: revisão estática manual, sondas próprias e os testes citados. Sem varredor automático: o diff não toca workflow nem acrescenta dependência.
