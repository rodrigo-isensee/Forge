---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-controle-git-neutro-2
commit: 7c21c1bf15580dfc5f14a93a25a82238928cc1c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1742, leitura da árvore antes e depois da suíte, E1.3864)

## Gatilhos
Gatilhos: controle do Forge (`scripts/suite-paralela.py`, a conferência da árvore pela suíte).

## Conclusão
**Veredito: aprovado.** A leitura passa a usar `git_neutro` (`bin/forge_controle.py:48`), não recua para o git comum quando falha e reprova se não consegue ler. No repositório do Forge, sem submódulo e sem filtro de conteúdo versionado, nenhum caso medido deixou de reprovar.

**afrouxamento real: sim.** São duas reprovações que existem na base e somem no head, medidas em repositório de brinquedo com o código dos dois lados: mudança sem commit dentro de submódulo (A1, com aviso) e mudança em arquivo com filtro de conteúdo e data vencida no índice (A2, sem aviso). O aviso não substitui a reprovação: sai igual com ou sem mudança, e a suíte pode terminar verde.

O veredito e o afrouxamento são coisas separadas. A aprovação diz que o código é seguro para o uso de hoje; aceitar a conferência mais fraca é decisão do usuário (`R-CONFORMIDADE`, `R-DECISAO`), salvo se o autor mantiver as duas reprovações. Até lá, a linha `Rótulo:` do PR, que diz não haver afrouxamento, não corresponde ao medido.

## Achados
- A1 (recomendado) scripts/suite-paralela.py:500 · Arquivo editado, criado, apagado ou posto no índice dentro de submódulo durante a suíte reprovava na base e agora só avisa (reproduzido). Manter a reprovação, comparando a pasta do submódulo antes e depois, ou levar o afrouxamento à decisão do usuário.
- A2 (recomendado) scripts/suite-paralela.py:500 · Arquivo do próprio repositório com filtro de conteúdo e data vencida no índice já sai como mudado na 1.ª leitura; a edição durante a suíte reprovava na base e agora passa, sem aviso (reproduzido). Comparar também o conteúdo dos arquivos já listados.

## Sondas

## Detalhe dos achados
Medição: `estado_da_arvore` e `conferir_arvore` da base (`2ded76de5`) e do head sobre a mesma mudança.

| Durante a suíte | Base | Head |
|---|---|---|
| Arquivo do repositório editado, apagado, criado, com outro modo, trocado por link, renomeado ou posto no índice | reprova | reprova |
| Config da cópia mudada; índice ilegível | reprova | reprova |
| Repositório aninhado criado ou registrado como submódulo | reprova | reprova |
| Submódulo com commit novo ou com a pasta apagada | reprova | reprova |
| Dentro do submódulo: arquivo editado, criado, apagado ou posto no índice | reprova | **passa, com aviso** |
| Submódulo com `ignore=all` na config e commit novo | passa | reprova (mais rígido) |
| Submódulo já sujo antes e editado de novo; `ignore=dirty`; arquivo ignorado | passa | passa |
| Arquivo com filtro de conteúdo, data em dia no índice, editado | reprova | reprova |
| Arquivo com filtro de conteúdo, data vencida no índice, editado | reprova | **passa, sem aviso** |

**A1.** Severidade baixa. Alcance: a ferramenta lê só o repositório em que o próprio script está, o Forge não tem submódulo e o modelo de projeto não a copia; perde a proteção quem mantiver uma cópia do script num repositório com submódulo de pasta cheia. O reuso do resultado verde segue recusado nesse caso (`hash_da_arvore`). Há como manter a reprovação sem abrir o repositório aninhado: um retrato da pasta (nome, modo e resumo do conteúdo, sem a pasta do git), lido antes e depois. No brinquedo, ele reprovou editado, criado e apagado e não rodou programa definido no submódulo; o custo é reprovar também arquivo ignorado criado ali. Ler o submódulo com o próprio `git_neutro` deu o mesmo resultado sem esse custo, mas abre o repositório aninhado. Esforço P. Dono: autor do PR.

**A2.** Severidade baixa. O git protegido não roda o filtro; sem ele, o arquivo de data vencida difere do índice nas duas leituras, e as duas listas ficam iguais. O Forge não versiona filtro. O reuso segue recusado, porque a árvore conta como suja. A frase do PR de que, sem submódulo, a leitura devolve o mesmo de antes não vale neste caso. Esforço P. Dono: autor do PR.

## Testes com o valor esperado mudado
Em `tests/test_controle_git_neutro.py`, nenhum perdeu conferência; todos passam a exercer `estado_da_arvore`, que chama a função conferida antes:
- `test_programa_definido_depois_da_primeira_leitura` (linha 169): o mesmo estado limpo, em texto no lugar de bytes, e segue exigindo que o programa não rode.
- `test_suite_avisa_nao_reusa_e_nao_roda` (linha 324): a lista de submódulos vira o texto do aviso com o nome; o reuso recusado e o programa que não roda continuam.
- `test_troca_de_commit_do_submodulo_continua_a_vista` (linha 336): a mesma linha de estado, em texto.
- `test_suite_sem_o_modulo_reprova_e_nao_roda_o_git_cru` (linha 377), o quarto que o PR cita: usa o estado real em vez de um montado à mão; a reprovação esperada é a mesma.

Nenhum deles prova a edição dentro do submódulo durante a suíte, o comportamento do A1.

A isenção de mutação tem motivo verdadeiro: a condição está em `bin/forge-check:695`, provada na spec `v0480-d5-filtro-decisao-4.json`.

## Provas executadas
- `test_controle_git_neutro`, na minha cópia: 33 testes, OK.
- CI deste commit (run 51645232704): as dez partes da suíte e a mutação do diff verdes; pendente só a `bateria`, que espera parecer.

- ci: 7c21c1bf15580dfc5f14a93a25a82238928cc1c8 verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Li o diff e não vi segredo; não rodei varredor de segredos.
