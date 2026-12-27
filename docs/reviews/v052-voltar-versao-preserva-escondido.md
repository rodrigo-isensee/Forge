---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-voltar-versao-preserva-escondido
commit: a643141a5d078ee8092333ad247e98bc903fdae3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052, volta de versão preserva o arquivo escondido (E900.449, PR 1810)

## Achados
- A1 (recomendado) bin/forge-voltar-versao:38 · `mostrar` é cópia da função de mesmo nome em bin/forge-atualizar:60, com o mesmo corpo. Levar as duas para bin/forge_versoes.py, que os dois scripts já importam, para o escape do nome ter uma fonte só.
- A2 (recomendado) bin/forge-voltar-versao:73 · `nome` repete a expressão `str(Path(".forge") / relativo)`, que segue escrita por extenso outras três vezes na função; e `marcas` é dicionário aqui e lista em `voltar_projeto`. Usar `nome` nas quatro e dar outro nome à lista.

## Sondas

## Parecer
**Aprovado.** O arquivo marcado no índice e com mudança local deixa de ser sobrescrito pela volta, fica como estava e é listado com o que fazer. É um comportamento só, dentro do tamanho por item. Os dois achados são de duplicação e nome, e não pedem commit novo neste PR.

afrouxamento real: não. Em relação à develop, a volta grava em menos arquivos e ganhou uma parada nova (marcas ilegíveis). Nenhuma regra, asserção ou guarda saiu.

- ci: a643141a5d078ee8092333ad247e98bc903fdae3 verde

Run 51896316704: as 10 partes da suíte, a instalação, a catraca e a mutação das 3 specs do diff verdes.

### A leitura das marcas reaproveita o que o PR 1784 trouxe?
Sim, sem segunda versão da mesma leitura. São duas perguntas em dois momentos:

| Leitura | Quando | O que decide |
|---|---|---|
| `marcados` (`ls-files -v -s`), nova | antes da cópia | o que não pode ser copiado por cima, nas duas marcas |
| `ls-files -t`, do PR 1784 | depois da cópia | o que fica fora do `git add`, só `skip-worktree` |

Uma não substitui a outra: com o checkout esparso, a marca some quando a cópia devolve o arquivo ao disco, e é isso que o deixa entrar no registro. Com a leitura de antes, esse arquivo ficaria de fora. A comparação por `hash-object`, pelos filtros e byte a byte, segue o critério de `era_assim_antes`, com outra pergunta (índice, e não o commit de antes).

### Os quatro mutantes mortos por erro do teste provam a guarda?
Sim; nenhum pede teste novo. Resposta por leitura do código e dos testes, com a spec verde no CI: a tentativa local do `forge-mutante` foi recusada por carga.

| Guarda | Por que cai por erro | Prova a guarda? |
|---|---|---|
| Ausente do disco volta (`:58`) | sem ela o arquivo não é copiado, e o teste não o acha para ler | Sim: o erro é o próprio defeito, o arquivo que não voltou |
| Campo vazio do `ls-files` (`:49`) | o campo vazio não se separa em dois | Sim: a guarda existe só para evitar essa quebra |
| Só o marcado é comparado (`:74`) | o arquivo sem marca não está no dicionário | Sim: tirar a guarda não tem outro efeito além da quebra |
| Marcas ilegíveis param (`:118`) | o programa quebra ao consultar `None` | Sim, a parada. O dano de verdade, copiar sem saber as marcas, é provado por asserção no mutante vizinho, o do erro do `ls-files` ignorado (`:47`) |

### A spec antiga alterada
`tests/mutantes/v052-voltar-versao-esparso.json` troca o teste de um mutante e acompanha a linha mudada de outro. A troca é necessária: o caso antigo tem mudança local e agora é pulado antes do `git add`. O teste novo usa o arquivo marcado e sem mudança, que ainda chega a essa guarda. O teste antigo continua na suíte, sem asserção a menos.

### Junção com o PR 1808
- **Limpa:** a junção simulada do head de código com `a7b5261b9` não tem conflito. O 1808 muda `bin/forge_versoes.py`; este muda `bin/forge-voltar-versao`.
- **Um não muda o comportamento do outro:** o 1808 troca a conferência feita antes da confirmação; este age depois dela, na cópia. Na árvore junta, os testes dos dois PRs passam (61) e as sondas deste parecer dão o mesmo resultado que no head.
- **O que o 1808 promete segue valendo:** a conferência não roda o filtro do projeto. A comparação nova pode rodá-lo, só depois da confirmação e só em arquivo marcado, etapa em que a volta já o rodava na develop.

### O que foi conferido
- `tests/test_voltar_versao_escondido.py` e `tests/test_voltar_versao_esparso.py` no head: 29 testes verdes aqui.
- Sondas em repositório descartável, base contra head: arquivo com as duas marcas, nome com espaço e acento e volta repetida perdiam a mudança na base e a preservam no head. Marcado, presente e mudado com o esparso ligado é recusado na conferência, nas duas.
- Regras de leitura do `docs/engineering/praticas.md`: nomes e duplicação nos achados; regras com ID e ADRs sem ressalva. A segurança tem parecer próprio, aprovado.

### Limite declarado
A mudança escondida só de permissão ainda é sobrescrita, como na develop. Está no corpo do PR e registrada como ideia; não bloqueia.
