---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-rede-do-forge-check
commit: a5b4d4833f7dc797b14f62a703aaa02efe178e47
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, rede do forge-check (E900.61 e E900.101, PR 1743), 3.ª rodada

- ci: a5b4d4833f7dc797b14f62a703aaa02efe178e47 verde

## Gatilhos
Gatilhos: arquivo protegido do controle (`bin/forge-check`), uso de credencial

## Achados

## Sondas

## Parecer
Aprovado. Os dois achados da rodada anterior estão fechados e o delta não trouxe outro.

afrouxamento real: não. Comparado com a base `7fefdd11cd33f4d4df2269402ebb65380c6459d5`, em 25 combinações de config rodadas nos dois comandos, nenhum caso ficou mais aberto; onde há diferença, este commit é mais fechado.

## Estado dos achados anteriores
Delta lido: `35f9e2363935a76f464d23892fe5a53f8c535485..a5b4d4833f7dc797b14f62a703aaa02efe178e47`, no domínio só `bin/forge_pareceres.py`.
- **A1, fechado** (`bin/forge_pareceres.py`, `protocolos_de_rede`). S1 e S2 repetidas: 128 e nenhum pedido ao servidor, como na base. Vale também para a restrição geral, a do ambiente, a da cópia e a do protocolo de arquivo. A cópia só restringe: ela não reabre o que o usuário recusou, e a base deixava reabrir. Teste: `test_protocolo_proibido_segue_proibido`.
- **A2, fechado** (`bin/forge_pareceres.py`, `rede_do_usuario`). Em seis formas de nome com parte do meio, o aviso mostrou só o começo e o fim. Teste: `test_aviso_so_na_falha_e_so_com_o_nome_da_chave`.

## Pontos que o autor deixou
- **`user` em http ou https sem seguir desvio: aceitável.** As opções vão no último escopo lido e pelo nome de cada chave, e venceram as chaves por URL da cópia e do usuário. O endereço pedido segue funcionando com `user`. O custo cai só em quem escolheu `user` e tem servidor que desvia: o comando falha, e o usuário resolve com o endereço final ou com `always`. Sem restrição, o desvio segue como antes.
- **Desvio seguido pelo git 2.53 com `protocol.allow=user`: confirmado.** No git comum, com servidor local, o desvio é seguido com `user` na chave geral e também com `user` em http e https ao mesmo tempo. Com `user` só em http, ou na geral com https em `always`, não é. Não apurei a causa no código do git. Neste ponto o PR cumpre o que a documentação do git promete.
- **`alias.credential-x` inteiro no aviso: aceitável.** Esse nome só aceita letras, números e hífen, é o que a pessoa precisa para achar a chave, e o valor não sai. Com parte do meio, o nome é cortado como os outros.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei os 25 testes de `RedeDoUsuario`, verdes; suíte e mutação das cinco listas do PR, verdes no CI deste commit. Sondas em repositório de brinquedo, com servidor só local. Lacunas: só git 2.53.0; https com certificado e conta reais não foi exercitado.
