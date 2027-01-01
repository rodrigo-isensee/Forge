---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-rapidos
commit: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, testes do forge-fechar mais rápidos (PR 2064, E900.1549)

São duas rodadas no mesmo arquivo. A que vale é a segunda, no fim.

## Rodada 1 (df3d085d236f19bfa55a2106b2accb11ee823b79, reprovado)

Reprovado por dois defeitos do apoio novo, os dois com o CI vermelho e reproduzidos aqui. As correções são pequenas. Fora deles, o repositório copiado é igual ao montado direto e os falsos fazem o mesmo que antes.

- CI daquele head, concluído: vermelho nas partes 2/10 (A1) e 10/10 (A2) da suíte e, por causa delas, no agregador `bateria`. O resto passou, incluída a mutação da spec nova. Nenhuma das duas falhas é de prazo.
- Afrouxamento na rodada 1: não. O `forge-fechar` não muda, e nenhum teste dos dois módulos saiu ou perdeu asserção. O caso sha256 (A1) deixou de ser montado, mas o teste dele acusa: a perda não é silenciosa. Isso vale enquanto a correção for na chave do modelo; tirar ou trocar a asserção de `tests/test_fechar_limpar_clone.py:675` seria afrouxar.

### Achados da rodada 1
- A1 (bloqueante) tests/apoio_forge_fechar_rapido.py:34 · A chave do modelo ignora o ambiente do teste. O teste que refaz o setUp com GIT_DEFAULT_HASH=sha256 recebe o modelo sha1 já guardado e falha. Pôr na chave as GIT_* de `teste.env`, com a pasta do teste neutralizada, e cobrir com teste e mutante.
- A2 (bloqueante) tests/apoio_forge_fechar_rapido.py:14 · O apoio importa `ambiente_git` sem pôr tests/ no caminho de importação: carregado como `tests.<módulo>`, quebra, e `test_todo_modulo_de_tests_carrega_como_tests_modulo` reprova. Pôr antes da linha 14 o ajuste de caminho que `tests/apoio_git_armadilha.py:16` usa.

### Sondas da rodada 1
- S1 · `test_fechar_limpar_clone.LimparCloneNaoListado.test_clone_de_repositorio_sha256_sem_nada_unico_sai`, sozinho · espera: verde · obtido: falha, 'sha1' != 'sha256'
- S2 · carregar `tests.apoio_forge_fechar_rapido` a partir da raiz da cópia · espera: carrega · obtido: ModuleNotFoundError, No module named 'ambiente_git'

### Detalhe da rodada 1
**A1.** Severidade média, esforço P, dono: `qa-engineer`. O `setUp` roda primeiro no ambiente comum e guarda o modelo em sha1. O teste troca o ambiente e chama o `setUp` de novo (`tests/test_fechar_limpar_clone.py:672`), mas a montagem não roda outra vez. O que se perde é a prova de que o `--limpar` trata um clone sha256. Rodei o mesmo teste em memória de três formas: como está, falha; sem a cópia, como na base, passa; com as `GIT_*` do ambiente na chave, passa. Li os três pontos dos módulos do forge-fechar que trocam algo em volta do `setUp`, e só este muda o ambiente da montagem.

O que a correção precisa trazer:
1. A chave passa a levar as `GIT_*` de `teste.env`, com o caminho da pasta do teste trocado por um marcador. Sem a troca, o `GIT_CONFIG_GLOBAL` muda a cada teste e o modelo nunca é reaproveitado.
2. Um teste em `tests/test_apoio_forge_fechar_rapido.py`: mesma chave com `GIT_DEFAULT_HASH` diferente dá dois modelos, cada cópia no seu formato; mesma chave e mesmo ambiente em pastas diferentes dá uma montagem só.
3. Um mutante na spec do pedido que tire o ambiente da chave.

**A2.** Severidade baixa, esforço P, dono: `qa-engineer`. Com a pasta tests/ no caminho, o módulo carrega. O teste que reprova carrega todos os módulos, e este é o citado no CI.

**Os falsos novos provam o mesmo que os antigos.** Nos três (`gh`, `git` e `forge-check`), só a primeira linha muda; o resto do texto é idêntico. Nenhum teste do forge-fechar põe um shell falso no PATH, e os dois que releem o texto de um falso não dependem da primeira linha (`tests/test_fechar_ready_espera_catraca.py:155`, `tests/test_fechar_trava_pr.py:131`).

**O modelo fica em pasta só do processo.** A pasta sai do sorteio do sistema com modo 0700, guarda só o remoto e o projeto, e é apagada no fim do processo. Cada cópia aponta para o remoto dela, e o apoio para se o endereço do modelo não estiver na configuração.

**A cópia é igual à montagem direta.** Com datas fixas, comparei arquivo a arquivo (conteúdo e modo), mais refs, remoto, índice, estado e verificação de integridade: 130 itens no `test_fechar` e 168 no `test_fechar_automatico`, nenhuma diferença, na primeira e na segunda cópia do processo. Do arquivo de índice comparei o conteúdo listado, não os bytes. As 17 linhas da montagem são as da base.

**Nada do forge-fechar deixa de ser testado nos dois módulos.** São 115 e 77 testes, com os mesmos nomes da base e o mesmo número de asserções. A única perda achada nos módulos que herdam o `setUp` é a do A1.

**Specs de mutação antigas.** Para as 21 specs que citam os dois módulos, a leitura do diff, somada à comparação acima, basta: programa, testes, repositório de partida e corpo dos falsos são os mesmos, então o mutante que morria segue morrendo. Nenhuma das 17 que não rodaram precisa rodar antes da junção. Isto é dedução, não execução: tentei três mutantes de `tests/mutantes/v049-mescla-automatica-c4.json`, e a ferramenta recusou por CPU estrangulada.

Fora das 21, uma precisa rodar depois da correção do A1 e antes da junção: `tests/mutantes/v052-fechar-limpar-reflog-5.json`, no mutante da guarda "o clone de repositório sha256 sem nada único sai". O teste dele é o que naquele head falhava, então ali ele não provava nada.

**Ferramentas da rodada 1.** Rodei o módulo novo (9 testes, verde), o teste do A1 e as sondas; a suíte inteira ficou com o CI. O registro completo dos jobs não abriu, por destino de rede não liberado: li as anotações do CI, que trazem uma falha de teste em cada parte vermelha.

## Rodada 2 (delta df3d085d236f19bfa55a2106b2accb11ee823b79..3f1fb20aec6fabfb274ee6e4e71c65bd60962170, aprovado)

A1 e A2 estão fechados, e não achei defeito novo no delta. Falta uma execução antes da junção: a spec `tests/mutantes/v052-fechar-limpar-reflog-5.json`, que aqui foi recusada por CPU.

- ci: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170 verde
- afrouxamento real: não. O delta só toca testes, apoio e spec. O `forge-fechar` e `tests/test_fechar_limpar_clone.py` são os da base, com a asserção do sha256 intacta. Nenhum teste saiu, e os mutantes M1 a M7 seguem na spec (o M2 só acompanha o nome novo da variável).

## Gatilhos
Gatilhos: controles do Forge (testes das travas do forge-fechar)

## Achados

## Sondas

## Detalhe dos achados
- **A1 fechado** (4fcdd4d8a): `tests/apoio_forge_fechar_rapido.py:52` põe na chave a função que monta e o retrato do teste (`:31`). A sonda S1 agora passa. Provas: `test_ambiente_trocado_monta_outro_modelo_no_formato_pedido` e `test_pasta_do_teste_no_ambiente_nao_monta_outro_modelo`; mutantes M8 e M10.
- **A2 fechado** (4fcdd4d8a): `tests/apoio_forge_fechar_rapido.py:16` põe tests/ no caminho antes do import. A sonda S2 agora carrega, e a parte 10/10 do CI está verde.

**O que o retrato cobre.** O ambiente inteiro do teste, com a pasta dele trocada por um marcador; o conteúdo da config global e do `git` que o PATH acha; e o método `git`. No módulo automático, a chave leva também a montagem de base, o método `pareceres` e os textos dos pareceres (`tests/test_fechar_automatico.py:64`).

**O que fica de fora.** Um arquivo incluído pela config global, a config do usuário quando `GIT_CONFIG_GLOBAL` não está definida, a máscara de permissão do processo e uma troca feita dentro de uma função que a montagem chama. Por busca nos módulos `test_fechar*`, não achei `setUp` que monte pelo modelo e caia num desses casos. O apoio avisa que o que o retrato não vê vai na chave. Não é achado.

**O modelo continua reaproveitado.** Em 18 `setUp` de três classes, em pastas diferentes, foram montados 2 modelos: o de partida e o com pareceres.

**A spec que falta rodar.** Tentei uma vez, no head novo, e a ferramenta recusou por CPU estrangulada, sem executar nada; não usei variável de escape. Pela leitura, o mutante M39 deve morrer: com ele o tamanho do sha fica em 40 (`bin/forge-fechar:1151`), o reflog de sha256 não casa, o clone fica, e o teste exige que ele saia. Isto é dedução, não execução. Se a spec rodar e o M39 sobreviver, este parecer precisa de nova rodada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei o módulo do apoio e o teste do A1 (17 testes, verde), a sonda S2 e a contagem de modelos. A suíte inteira e a mutação da spec do pedido ficaram com o CI, verde no head.
