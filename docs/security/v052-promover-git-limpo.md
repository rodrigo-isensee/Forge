---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-git-limpo
commit: 7496a1b5136733bf59333a550b63216899c08152
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.984 (PR 1987, volta 1)

Gatilhos: controle do Forge (script da promoção, chamado pelo hook de portão)

- ci: 7496a1b5136733bf59333a550b63216899c08152 verde

Resumo: o A1 está fechado e nenhum programa definido só pela cópia rodou. A busca do modo completo, porém, ainda obedece à config da cópia em dois pontos, e com eles a promoção aceita uma leva que ela mesma recusa numa cópia sem a troca. O modo de conferência, que o hook usa, não faz busca.

afrouxamento real: não. O delta só acrescenta uma recusa e troca o texto de uma falha; nenhuma conferência saiu. A2 e A3 não vêm deste PR: o endereço foi sondado também na base, com o mesmo resultado, e a linha da busca do A3 não mudou no delta.

## Achados
- A2 (bloqueante) scripts/promover-homolog.py:104 · a config da cópia ainda troca o endereço que a busca lê, e a promoção confere outro repositório com saída 0; a recusa nova só vê o grupo de remotos. Reproduzido por config da cópia, include e config.worktree. explorável: S2
- A3 (bloqueante) scripts/promover-homolog.py:416 · a busca usa o mapa de branches da config da cópia: a base da comparação pode vir de outra branch do mesmo remoto, e a promoção sai com 0. Reproduzido. explorável: S3

## Sondas
- S2 · promoção completa em cópia de brinquedo, leva com parecer reprovado e o endereço do remoto trocado pela config da cópia · espera: rc=1 · obtido: rc=0, com o comando de merge impresso
- S3 · promoção completa em cópia de brinquedo, leva com parecer reprovado e o mapa de branches da busca trocado pela config da cópia · espera: rc=1 · obtido: rc=0, com o comando de merge impresso

## Detalhe dos achados
Lido: o delta `41d82c314..7496a1b51` do script, os testes e o guia.

**A1 fechado** (`scripts/promover-homolog.py:104`). A mesma sonda sai com 1, sem rodar programa, com o origin em https e em ssh, na promoção e no `--dry-run`. O teste `test_grupo_com_o_nome_do_remoto_e_recusado_venha_de_onde_vier` cobre config da cópia, include e config.worktree, nas formas https, ssh e local; o módulo passa (9 testes).

**A2 e A3.** Severidade média: exigem escrita na config da cópia de quem promove, não há caminho remoto, nenhum programa roda e o script não mescla. O ganho é real: nas duas sondas a mesma leva sai com 1 sem a troca e com 0 com ela, com o commit certo da develop no comando impresso, então a trava pelo head não a segura. Deviam ter saído na 1.ª rodada, que olhou só se rodava programa. Dono: autor do PR. Esforço P.
- **Correção mínima do A2:** antes da busca, comparar o endereço já resolvido do `origin` com o `repository` do manifesto do plugin, como o hook da promoção faz (`conferir_origin`, em `hooks/parecer.py`). O endereço resolvido mostrou o desvio nas três origens da config.
- **Correção mínima do A3:** a busca diz as branches que lê e ignora o mapa da cópia. Conferido à parte: com o mapa explícito, a base saiu certa nas quatro formas sondadas.
- Teste: S2 e S3, e a promoção honesta com a mesma saída.

**Endereço do `origin`: segura este PR.** O repositório esperado já está declarado, no `repository` do manifesto ao lado do script. Trocar o endereço do próprio `origin` dá o mesmo resultado da S2, e a correção do A2 fecha os dois; recusar só a reescrita deixaria o mesmo efeito por outra chave.

**Ambiente, à parte: severidade baixa, não bloqueia.** O grupo de remotos ou o desvio de endereço injetado pelo ambiente ainda vale na busca, e o grupo roda o programa que indicar. Quem controla o ambiente de quem promove já escolhe os programas que ele roda, e a busca precisa dessa via para proxy e credencial. A cópia sozinha não chega a ele. Sem ação neste PR.

**Mensagem de falha:** a busca manda conferir rede, credencial e configuração; a leitura local manda rodar o comando citado. Nenhuma mostra endereço nem credencial.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, o módulo de teste da etapa e sondas locais em repositório e remoto descartáveis; suíte e mutação são as do CI.
