---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-com-filtro
commit: 8211c1ef62b1c9c022bc02288b92f116617df896
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, volta de versão em projeto com filtro na própria config (E900.440, PR 1808)

Aprovado, sem achado no diff. Afrouxamento real: não.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda a leitura que decide se o projeto tem mudança não salva.

## Achados

## Sondas

## Respostas ao brief
- **Sobra na volta alguma conferência que rode programa definido pelo projeto?** Na conferência de mudanças não salvas, não: `bin/forge_versoes.py:649` a `bin/forge_versoes.py:651` só usam `aninhados` e `estado`, que leem por `_git_neutro`. Com filtro, monitor de arquivos, gancho, conversor de texto e comparador externo armados no projeto e no submódulo, nenhum rodou nas 91 leituras da sonda. Na develop, o filtro e o gancho do projeto rodavam. Depois da confirmação, a troca de branch e o registro da volta seguem com o git comum, como na develop e como o PR declara.
- **A recusa pode ser enganada para aceitar mudança real?** Achei um caso que a develop recusa e o head aceita, sem perda: o arquivo que passa por filtro e tem na pasta exatamente o conteúdo que o git já guarda. Na volta inteira, com a atualização mesclada e sem mesclar, o arquivo ficou como estava, o git seguiu mostrando a mudança e ela não entrou no registro. A troca no mesmo instante em que o git grava o arquivo, descrita no parecer do PR 1776, usa a mesma leitura; aqui, 60 de 60 tentativas foram recusadas.
- **Afrouxamento real: não.** Nenhuma regra, teste ou controle protegido perdeu exigência. Duas situações que a develop aceitava passam a ser recusadas: arquivo novo que a config esconde, no projeto ou no submódulo em outro commit, e o arquivo com filtro e só a data mudada, declarado no PR.

## O que foi conferido
- Develop e head comparados em 43 situações com filtro que não muda o conteúdo e em 48 com filtro que muda. Além dos casos acima, só mudou a decisão no arquivo que ninguém tocou e cujo filtro foi configurado ou trocado depois do commit: a develop recusava, o head aceita.
- Seguem recusados: troca do mesmo tamanho, inclusive com a data devolvida e com config que manda o git comparar menos dados; permissão, apagado, renomeado, já no índice, link trocado e arquivo que virou link; submódulo mudado, com arquivo novo, apagado ou com o commit já no índice.
- Config ou índice que não se lê: a volta para, sem dar o projeto por limpo.
- A condição que saiu do código (`git status` que falha) continua coberta por `_git_neutro` (`bin/forge_versoes.py:527`), com teste e mutante próprios.
- Módulos `tests/test_voltar_versao.py` e `tests/test_atualizar_grava_git_neutro.py` no head revisado: 32 testes verdes aqui.
- CI do head revisado (run 51893236626): as 10 partes da suíte, a instalação e a mutação das 2 specs do diff verdes; falta só a etapa que espera o parecer.

## Limites
- Medido com o git 2.53.0, num sistema só. Na volta inteira, a troca do plugin foi de mentira, como nos testes.
- O filtro definido na config da própria pessoa, fora do projeto, continua valendo na leitura, como no `forge-upgrade`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas em repositórios descartáveis e o CI; nenhuma varredura adicional foi rodada.
