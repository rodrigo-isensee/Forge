---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-projeto-com-filtro
commit: 380bc76ed55f1e5610c1d667758a4df189a53bfc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, atualização de projeto com filtro na própria config (E900.281, PR 1776)

Aprovado, sem achado no diff. Afrouxamento real: não.

O brief pedia o head a3ac214214d08b38a7115d05eb320b3ff04c3193, que teve um mutante vivo no CI. O autor enviou 380bc76ed55f1e5610c1d667758a4df189a53bfc, que só muda `tests/test_atualizar_git_neutro.py`. Este parecer vale para o head novo; as sondas rodaram no anterior, com o mesmo código em `bin/`.

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque o diff muda o que a conferência aceita como projeto limpo.

## Achados

## Sondas

## Respostas ao brief
- **Algum programa da config do projeto roda?** Não. As duas leituras novas (`bin/forge_versoes.py:564` e `bin/forge_versoes.py:567`) passam por `_git_neutro`, a mesma proteção de antes. Com filtro, monitor de arquivos, ganchos, conversor de texto e comparador externo armados, no projeto e com filtro e monitor também no submódulo, nenhum rodou.
- **Passa alguma mudança que a develop recusa?** Um caso só, o declarado no PR: a troca do mesmo tamanho, no mesmo arquivo e no mesmo instante do relógio em que o git o gravou. Para acontecer, foi preciso um programa gravar logo depois do git: 6 de 60 tentativas na leitura e 6 de 40 na atualização inteira. O relógio dos arquivos anda de 1 ms em 1 ms na máquina medida.
- **Isso é aceitável aqui?** Sim. Nas 6 atualizações que seguiram, a troca continuou na pasta, e na que examinei o git da pessoa ainda a mostrava como mudança e ela ficou fora do commit. A conferência existe para não perder trabalho, e nada se perdeu. Quem consegue gravar no projeto nesse instante não ganha acesso novo.
- **É afrouxamento? Afrouxamento real: não.** Nenhuma regra, teste ou controle protegido perdeu exigência. O que deixa de ser recusado, fora o caso acima, é arquivo que ninguém tocou. A dúvida segue recusada: só a data mudada, dado que falta no índice ou saída do git em outro formato (`bin/forge_versoes.py:551`).
- **Marca no índice, submódulo e link simbólico?** Arquivo marcado para o git ignorar mudanças: resultado igual ao da develop. Submódulo em outro commit ou com troca de conteúdo: segue recusado; o submódulo limpo com filtro próprio passa a ser aceito, pela mesma leitura. Link trocado por outro do mesmo tamanho, e arquivo que virou link: seguem recusados.

## O que foi conferido
- Seguem recusados, igual à develop: troca do mesmo tamanho, arquivo substituído com a data devolvida, só a permissão mudada, apagado, índice com outro objeto e config que manda o git comparar menos dados. Índice dividido e de versão 4: limpo aceito, mudado recusado.
- Falha das leituras novas para a atualização, sem dar o projeto por limpo (`test_indice_que_nao_se_le_para`).
- Módulo `tests/test_atualizar_git_neutro.py` no head revisado: 35 testes verdes aqui.
- CI do head revisado (run 51838969613): as 10 partes da suíte, a instalação e a mutação das 2 specs do diff verdes; faltam só as etapas que esperam parecer.

## Limites
- Medido com o git 2.53.0. Em disco com relógio de arquivo mais grosso que 1 ms, o instante do caso acima é maior; não medi nenhum.
- Rodei o `forge-upgrade` inteiro; do `forge atualizar`, li os passos seguintes, sem rodá-los.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas em repositórios descartáveis e o CI; nenhuma varredura adicional foi rodada.
