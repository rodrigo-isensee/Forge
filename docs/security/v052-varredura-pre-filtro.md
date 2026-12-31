---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-varredura-pre-filtro
commit: bac18653f21cbef854189e49d452f698181f9eab
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, pré-filtro da varredura de segredo (PR 2048, E900.1462)

Aprovado na revalidação. O A1, único bloqueante da rodada anterior, está fechado, e o conserto não trouxe defeito novo.

- ci: bac18653f21cbef854189e49d452f698181f9eab verde
- afrouxamento real: não. O filtro só tira do laço linhas em que nenhum dos padrões casa, quem decide segue sendo o laço, e a falha do filtro recusa. O conserto só acrescenta um teste ao plano.

## Gatilhos
Gatilhos: controles do Forge, varredura de segredo

## Achados

## Sondas
- S1 · `test_testes_tocados.MapaCobreOQueOsTestesLeem` e `test_contribuicao_pre_filtro` no head · espera: verde · obtido: 10 testes, OK (na rodada anterior, 1 falha)
- S2 · 2880 linhas sintéticas (byte nulo, inválido, TAB, CR, segredo cortado, exceção) em 4 locales, laço da base contra o do filtro, em b467cd536 · espera: mesma saída e código · obtido: 48 rodadas iguais, 1252 linhas de achado na base
- S3 · `bin/forge-testes --listar scripts/verificar-contribuicao.sh`, sem e com `--afetados` · espera: `test_contribuicao_pre_filtro` nos dois planos · obtido: está nos dois

## Detalhe dos achados
**Delta lido:** b467cd536b4d9e4539c045a8fbb38def77f547ed até bac18653f21cbef854189e49d452f698181f9eab, uma linha em `tests/test_contribuicao_pre_filtro.py:17`. Nenhum arquivo do domínio mudou: a guarda é a mesma já lida.

**A1 fechado.** O módulo novo não rodava no plano dos afetados quando a guarda mudava. O autor declarou `COBRE` no próprio módulo, no lugar de mudar a lista de `bin/forge-testes`. É a forma que a ferramenta prevê (`bin/forge-testes:586`), e o módulo entra no plano (S3). O teste que falhava passa aqui (S1) e no CI. Limite conhecido da forma: no plano local acima do teto de testes, quem entra pelo `COBRE` vem depois da lista e só se couber. Hoje cabe, e o CI roda a suíte inteira de todo modo.

**A guarda, por caminho de perda procurado** (lido na rodada anterior, que não foi enviada; o script não mudou desde então):
- **Âncora:** nenhum padrão de `scripts/verificar-contribuicao.sh:16` a `:26` tem âncora. O texto que o laço testa é um trecho contínuo da linha inteira, então o que casa nele casa nela.
- **Troca do caminho do CI:** a substituição da linha 64 só põe um `@`, que não entra em nenhum padrão; não cria achado que o filtro não veja.
- **Byte nulo:** já saía na captura de `linhas`, antes do filtro, igual na base.
- **Caractere inválido e locale:** o `-a` impede que o filtro troque as linhas por um aviso de arquivo binário. Filtro e laço rodam no mesmo locale; S2 cobre quatro.
- **Quebra de linha:** cada linha leva nome e número, então nenhuma candidata fica vazia nem se perde na quebra final cortada.
- **Erro do filtro:** código acima de 1 recusa, e a entrada que não abre também. O código 2 recusa o envio em `.githooks/pre-push:228` e reprova o passo do CI em `.github/workflows/ci.yml:680`. Na segunda passada do hook (`.githooks/pre-push:384`) é só aviso, como já era.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A S2 não foi repetida nesta rodada, porque o script não mudou. A suíte inteira ficou com o CI.
