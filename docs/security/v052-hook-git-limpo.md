---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.997 (PR 1986, volta 2)

Gatilhos: controle do Forge (hook de portão)

Resumo: o A1 está fechado. Em todas as formas de endereço e de config testadas, ou a promoção recusa, ou o servidor aberto é o conferido.

- ci: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984 verde

afrouxamento real: não. A forma do endereço só ficou mais estreita (nenhum endereço novo aceito em 1.523.520 combinações comparadas com a base), a config da cópia deixou de escolher o programa e a rede da leitura, o prazo do git caiu e toda falha segue recusando. A leitura do remoto passa a aceitar a config que o ambiente da sessão injeta, como nas outras ferramentas; isso não dá poder novo, porque quem controla esse ambiente já escolhia, na base, os programas que o hook roda.

## Achados

## Sondas

## Detalhe dos achados
Delta lido: `12486b4546813f2fef6afb9881c184fc34aae634..fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984`; no domínio, só `bin/forge_pareceres.py`. Reli também a leitura do remoto em `hooks/parecer.py:1062` a `1097` e o git comum que ela usa.

**A1 fechado** (`bin/forge_pareceres.py:22` a `26`): no ssh, o usuário é lista fechada, e o separador depois do host depende de haver esquema. As sondas S1 e S2 da volta anterior, refeitas neste head, saem com rc=2, recusa pelo origin e nenhuma chamada ao ssh. Teste: `test_tabela_de_enderecos`.

**A2 segue fechado:** o desvio pelo ambiente da sessão recusa, pelas duas formas de injetar config.

**A classe inteira, com a promoção honesta de brinquedo e o destino gravado:**
- Grupo de remotos com o nome `origin`: fechado. A leitura é um `ls-remote`, que não expande grupo; o destino foi o conferido.
- Endereço trocado por `url.*.insteadOf`: fechado. O endereço é conferido já trocado, sem e com a config do ambiente. Recusa com a troca na config da cópia, em arquivo incluído, em inclusão condicional, na config da worktree e no ambiente.
- Mapa `remote.origin.fetch`: fechado. O hook não busca: usa os commits lidos do remoto e exige que as refs locais da homolog e da main sejam iguais a eles. Ref local trocada recusa.
- Outros: segundo endereço, endereço só de envio, auxiliar de transporte, proxy, resolução de nome, programa do ssh e arquivos antigos de remoto. Recusam ou abrem o servidor conferido.

**O git como leitor de referência:** dos endereços que a forma aceita, li uma amostra. No ssh, 1.500: 825 com o host conferido, 675 que o próprio git recusa, nenhum com outro host. No https, 400: todo pedido feito foi ao host conferido; nos outros 234 não houve pedido. Espaço nas pontas e esquema em maiúsculas passam na conferência, mas o git recusa ou abre o mesmo host.

**Exceção do `origin_do_forge` (`bin/forge-check:1623`):** vale a análise da volta anterior. A forma mais estreita só põe mais cópias do lado restrito; no outro clone da área, quem escreve o endereço já podia pôr qualquer outro.

`python3 -m unittest -q tests.test_hook_parecer_git_limpo`: 14 testes, OK.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, módulo de teste e sondas locais em repositório, casa, remoto e `gh` descartáveis, sem rede. A suíte e a mutação são as do CI.
