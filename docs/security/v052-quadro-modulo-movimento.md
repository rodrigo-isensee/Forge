---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-quadro-modulo-movimento
commit: 2fb582cfffe1769479cc91ad157c23554831e6a9
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, o `movimento` do quadro em módulo próprio (E900.1862, PR 2108)

**Veredito:** aprovado, com uma recomendação não explorável (A1).

Gatilhos: controles do Forge (`bin/forge-check` e `bin/forge_check_quadro.py`, caminhos protegidos pela catraca).

- ci: 2fb582cfffe1769479cc91ad157c23554831e6a9 verde

afrouxamento real: não. A árvore sintática da função movida é igual à da base, descontados o parâmetro `fc` e o prefixo `fc.`. Nenhuma recusa, ordem, texto ou asserção saiu, e o módulo nasce sob o prefixo protegido.

## Achados
- A1 (recomendado) bin/forge-check:14234 · não explorável: nada é gravado. Reproduzido: com o módulo presente mas ilegível (sem permissão, bytes inválidos, sintaxe quebrada ou vazio), o `movimento` sai com 1 e o erro cru, não com 2 e a mensagem. Só o módulo ausente sai com 2.

## Detalhe dos achados
- **A1, severidade informativa, esforço P, dono: `tech-lead`.** O `modulo_do_bin` só trata a falha de importação por ausência. Ele é anterior a este PR, não foi tocado e serve a todos os módulos; a novidade é o `movimento` passar a depender dele. A carga acontece antes de qualquer gravação, então a falha é fechada: quadro igual e histórico não criado nos quatro casos. O critério do brief "ilegível sai com 2" não se cumpre ao pé da letra; "nada grava" se cumpre. Correção mínima, em item próprio: no `modulo_do_bin`, tratar também erro de leitura, de sintaxe e de codificação com a mensagem e a saída 2, com teste. O módulo vazio pede, além disso, conferir que a função existe.

## O que foi conferido
- **Gravação só depois da conferência:** as recusas seguem todas antes do primeiro `acrescentar_ao_arquivo` (`bin/forge_check_quadro.py:61`), na mesma ordem.
- **Leitura sem seguir link:** `_ler_regular` segue em uso no módulo (`bin/forge_check_quadro.py:39`) e no `mover_no_quadro`. Com o `KANBAN.md` como link, o quadro e o alvo ficam iguais e sai o aviso; com o histórico como link, recusa e nada é gravado.
- **Trava e troca por temporário:** `travar_o_quadro`, `mover_no_quadro` e `linha_movida` não mudaram e seguem no caminho. Com a trava ocupada, o quadro fica intacto depois de 10 s, sem temporário deixado. O histórico é gravado antes da trava, com aviso, como na base.
- **Carga do módulo:** o nome é literal no código (`bin/forge-check:7195`) e a pasta do próprio `forge-check` vem primeiro na busca. Com o módulo presente, um arquivo de mesmo nome na pasta corrente ou em pasta indicada pelo ambiente não foi carregado.
- **Módulo ausente, link quebrado ou pasta no lugar do arquivo:** saída 2, quadro igual, histórico não criado. Teste do PR: `test_copia_sem_o_modulo_do_quadro_sai_com_2_e_nada_grava`.
- **Catraca:** `bin/forge_check_` em `PROTEGIDOS` (`tests/catraca.py:51`) pega o arquivo e a pasta de mesmo nome.
- **Selo:** `escritor_do_resultado` (`bin/forge-check:2334`) muda com o conteúdo do módulo, com a ausência dele e com uma pasta de mesmo nome, e volta ao valor anterior quando o conteúdo volta.
- **Mutantes:** as specs antigas passam a apontar para o módulo; as oito specs do diff estão verdes no CI.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a conferência da catraca e a mutação do diff estão verdes; pendem só os pareceres e o rótulo. Aqui rodaram `tests/test_sobreposicao_quadro.py` (100 testes, verdes) e as sondas, em pasta descartável. Não rodaram aqui a suíte completa nem a mutação.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura do diff, comparação da árvore sintática e sondas locais; nenhuma ferramenta de varredura foi usada.
