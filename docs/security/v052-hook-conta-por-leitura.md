---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-conta-por-leitura
commit: e9489b1bd35ed4190bf73f5ad470548a545fcdbb
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: PR 2110, a conta das linhas protegidas em cada leitura (v052 E900.1874)

## Resumo
O hook passa a contar as decisões do dono também na leitura do LF (`decisoes_do_lf`, `hooks/conformidade.py:2051`), à parte da conta que já existia. Partindo de um pedido comum, nenhuma edição aceita fez um leitor deixar de contar uma decisão.

afrouxamento real: não. As condições novas só acrescentam recusa: no Write, uma saída a mais antes da conta antiga; no Edit e no MultiEdit, um `or` com ela. Nas edições comparadas, nenhuma recusada na base passou a ser aceita.

## Gatilhos
Gatilhos: controles do Forge (`hooks/conformidade.py`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado neste diff. O que foi conferido:
- **Leitura igual à do leitor:** a conta nova usa o mesmo predicado e o mesmo corte de espaços do `linhas_de_decisao` do `forge-check`. O que não é texto vale vazio, e a decisão que falta recusa.
- **Write** (`hooks/conformidade.py:2137`): a conta nova decide antes da exceção das linhas em branco.
- **Edit e MultiEdit** (`hooks/conformidade.py:2133`): a exceção das linhas em branco ainda se aplica à conta nova, sem abrir brecha: ela exige as mesmas linhas não vazias, na mesma ordem, na mesma leitura do LF.
- **Edições geradas, em memória:** 99 mil, nos três modos, comparadas com a base e com os leitores. Nenhuma afrouxou.
- **Cadeias de edições, em memória:** 101.924, com 279.874 passos aceitos, a partir de texto comum. Nenhuma tirou decisão nem linha de portão da conta de um leitor.
- **Teste novo:** `test_a_decisao_conta_em_cada_leitura` e os outros três de `tests/test_hook_conta_por_leitura.py` passam nesta cópia.
- **Custo:** em 1 MB, a conta nova sozinha levou até 0,11 s, e a guarda inteira até 0,85 s, abaixo do prazo de 3 s do hook. Há textos que já passavam do prazo na base, e a conta nova não muda esse custo. O prazo vencido recusa na sessão vigiada (`hooks/_comum.py:3046`), como cobra `test_vigia_prazo_trava_sem_marcador_recusa_e_fora_da_sessao_vigiada_libera`.

Observações fora deste diff seguem no relatório da etapa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação e medida em memória e o teste novo. Não rodei o hook em processo próprio com sondas minhas; isso fica com o teste novo. A suíte e a mutação são as do CI do PR 2110 neste commit, verdes; não rodei nenhuma das duas nesta máquina.
