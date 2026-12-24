---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: baf8e189cc80fdd854a0c297f6dd7ceae806408c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v052, E900.95 (PR 1744)

- ci: baf8e189cc80fdd854a0c297f6dd7ceae806408c verde

## Parecer
Aprovado, sem achado. O A1 da rodada anterior está fechado e o delta não traz defeito novo.

Delta lido: de `49544236c` a `baf8e189c` (`bin/forge-check`, `tests/test_area_git_neutro.py`, as specs de mutação e o fragmento do changelog). O resto da entrega já estava julgado e não mudou.

**A1 fechado.** O `ls-files` passa a devolver o nome com os mesmos bytes, na forma em que a leitura da pasta já o dá. Os dois lados da lista coincidem, e o `git add` recebe um caminho que existe. O teste novo cobre a sonda da rodada anterior e vai além: na raiz e em `docs/`, com o arquivo mantido, mudado, renomeado, apagado e novo, compara nomes em bytes e conteúdos do remoto com a pasta. É melhor que a sugestão que eu tinha dado, porque o arquivo apagado também sai do que é salvo.

**O nome com bytes fora do UTF-8 estoura em algum ponto?** Não.
- Só a chamada do `ls-files` pede essa leitura. As outras chamadas de `_git_da_area` seguem com o padrão anterior.
- O nome lido assim só é comparado com a lista branca e devolvido ao git. Não vai à tela nem à mensagem do commit.
- Os avisos usam o nome de outra leitura, com o caractere de substituição, que se imprime. Sondei os três avisos com nome em latin-1, na raiz e em `docs/`: os seis saem inteiros, com código 0 e nada enviado.
- Sondei também nomes com quebra de linha, tabulação, aspas, asterisco e o próprio caractere de substituição: a área é salva igual ao disco, na primeira vez e na seguinte.

**"e mais N" conta certo?** Sim, nos três avisos, pela mesma função: cinco itens não trazem conta, sete dão "e mais 2". No aviso de credencial o item é a ocorrência (arquivo e linha), não o arquivo: seis no mesmo arquivo dão cinco e "e mais 1", o que está certo para quem vai consertar linha a linha.

**Mutantes conferidos à mão.** Os três refeitos ficaram melhores: agora cada um deixa o programa seguir com valor plausível (nome entre aspas, tamanho zero, lista vazia), e o teste cai pelo comportamento, não por erro de execução. Os testes ganharam as asserções que isso exige. Os quatro novos cobrem a leitura em bytes, o arquivo apagado e os dois lados da conta (mais de cinco, e exatamente cinco). As cinco specs passaram na mutação do CI.

**A terceira spec cabe na entrega?** Sim. As duas primeiras já têm oito mutantes cada, o teto por arquivo, e a guarda nova exige mutante declarado.

**A ordem limite, lista e busca ficou clara?** Sim, e o delta não a toca: lista não lida, atalho, arquivo grande e credencial, cada um com aviso e saída próprios, antes do commit.

**Os dois acréscimos fora do plano cabem?** Sim. São o arquivo de nome acentuado na raiz e o número da linha no aviso; os dois tratam do mesmo salvamento, e a regressão que o primeiro trazia acabou.

**As specs do PR 1739 seguem provando o que provavam?** Sim. No delta, só o trecho de um mutante acompanhou a linha que mudou; a troca aplicada e o teste apontado são os mesmos.

**Afrouxamento real: não.** Nenhuma recusa saiu nem ficou mais estreita. O delta desfaz uma recusa indevida que a própria branch tinha criado e volta ao que a base aceitava; tipo, tamanho e credencial seguem conferidos para esses nomes, como as sondas mostram.

**Testes e CI.** `python3 -m unittest tests.test_area_git_neutro`: 27 verdes nesta cópia. `forge-mutante --cobertura` contra a base: nenhuma condição descoberta. Suíte e mutação não rodaram aqui: no commit revisado, as dez partes da suíte, a instalação, as baterias e as cinco specs de mutação estão verdes no CI. A `catraca` espera o rótulo do dono.
