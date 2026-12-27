---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-sem-compilado-velho
commit: 5d7348377ec744a3989dbaff3d6b40d90600bb02
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052-mutante-sem-compilado-velho (PR 1812, E900.464)

Aprovado, sem achado. O diff troca três escritas diretas do `bin/forge-mutante` por uma gravação única (`bin/forge-mutante:589`), que grava os mesmos bytes no mesmo destino e acrescenta uma data própria ao arquivo.

afrouxamento real: não

## Gatilhos
Gatilhos: nenhum (parecer exigido pela classe C: `bin/forge-mutante` é sensível da catraca)

## Achados

## Sondas

## Detalhe dos achados
Respostas às perguntas do brief:

- **A mudança de data segue atalho para fora da cópia, que a escrita de antes não seguia?** Não. A escrita de antes já seguia o atalho, e a mudança de data segue o mesmo destino: o alcance é igual. A conferência do caminho não mudou: `alvo_seguro` (`bin/forge-mutante:565`) vem antes da gravação do mutante e da restauração, e `caminho_na_copia` (`bin/forge-mutante:1280`) antes da do trecho. Na sonda em projeto de brinquedo, as duas recusaram o atalho, e o arquivo de fora ficou com o conteúdo e a data intactos.
- **O contador pode repetir entre processos da mesma cópia?** Não. O contador é um por processo, e cada cópia pertence a um processo só: a pasta de trabalho é criada nova a cada rodada (`bin/forge-mutante:1711`), com uma subpasta por mutante (`bin/forge-mutante:1618`). O processo filho que roda os testes não passa pela gravação. Duas rodadas podem usar a mesma data, mas em cópias diferentes, cada uma com o seu compilado. Entre as linhas de execução do mesmo processo, 2000 escritas em 8 linhas deram zero repetição.
- **Afrouxamento real?** Não, comparado com a develop. Nenhuma guarda, recusa, limite ou classe de veredito saiu ou mudou. O efeito é mais estrito: o mutante deixa de sair como sobrevivente sem ter rodado, e o par conferido sozinho passa a rodar o próprio texto.

Também conferido:

- As três escritas da ferramenta em arquivo de código passam pela gravação única; não sobrou escrita direta fora dela.
- O diff não traz segredo, dependência, acesso à rede, workflow nem mudança em arquivo protegido da catraca. Em `tests/test_testes_tocados.py:715`, a lista só ganha o módulo novo.
- O merge da develop (o head) não alterou a ferramenta, o teste novo nem a spec em relação ao commit da correção.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum.

Provas: o CI do head de código 5d7348377ec744a3989dbaff3d6b40d90600bb02 está verde (suíte 1 a 10, mutação da spec do diff, instalação e catraca), à espera só do parecer. Rodados aqui: os 3 testes de `tests/test_mutante_compilado_velho.py`, verdes, e a sonda de brinquedo acima. Leitura estática do diff e do caminho de cada escrita. A suíte inteira e a mutação ficam no CI. Medido só em Linux.
