---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-forge-rapidos
commit: be2a278e8d5e5217227dfea4f426107c71631c0c
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, test_forge com o forge-check em fork (E900.1855, PR 2107)

## Achados
- A1 (recomendado) tests/test_forge.py:762 · O prazo por SIGALRM não tem teste: se `_armar_o_prazo` deixar de armar o alarme, a suíte segue verde e uma chamada presa trava o módulo. Testar com um script que dorme: espera `TimeoutExpired` e a saída parcial.
- A2 (recomendado) tests/test_forge.py:1646 · `projeto_existente` troca `self.repo` por outra pasta, e o `git init` com os três `git config` do `setUp` fica sem uso nesses testes. Copiar o modelo para um `self.repo` ainda inexistente e deixar o `git init` só nos dois testes que rodam o `forge_init` direto.

## Sondas

## Parecer
**Aprovado.** A mudança é só de preparação dos testes: o `forge-check` roda num fork e o projeto de partida é montado uma vez e copiado. Nenhum teste perdeu asserção, o processo filho não deixa estado para o teste seguinte e o modelo copiado não é alterado. Os dois achados são de manutenção e não pedem commit novo neste PR.

afrouxamento real: não. Nenhum teste sumiu nem mudou de nome, as chamadas de asserção são 2042 na base e no head, e nada em `bin/`, `hooks/`, `scripts/` ou `tests/config.json` muda.

- ci: be2a278e8d5e5217227dfea4f426107c71631c0c verde

Run 53257481422: as 10 partes da suíte, a instalação, a catraca e a mutação das specs do diff verdes.

### As quatro ressalvas do corpo do PR
| Ressalva | Julgamento |
|---|---|
| `rodar_na_raiz` com `ambiente_limpo()` | Aceita, e melhora. O resultado deixa de depender das variáveis `GIT_*` e `FORGE_*` de quem roda a suíte. O `HOME` segue o do teste, e nenhum teste dessas classes punha uma dessas variáveis para o `forge-check` ler. |
| Volta ao subprocesso com o `subprocess.run` espiado | Aceita. O teste da isca continua a ver as chamadas e o ambiente de cada uma. Os dois caminhos recebem o mesmo `env`, então o que a espia confere vale também para o fork. |
| Prazo por SIGALRM sem teste próprio | Funciona, conferido por sonda: o filho preso é morto no prazo, sobe `TimeoutExpired` com a saída parcial, e o alarme do pai não muda. A falta do teste é o A1. |
| `Cenario.mensagem` em subprocesso | Aceita. Compara a saída em bytes, e o apoio de fork devolve texto com a quebra de linha normalizada: trocar enfraqueceria o teste. |

### O filho deixa estado de um teste para o outro?
Não. A sonda rodou um script que, no filho, muda o ambiente, a pasta atual, a máscara de permissão, um módulo da biblioteca padrão e dois sinais, e deixa um descritor aberto. No pai, antes e depois, são iguais: ambiente, pasta atual, permissão, descritores, tratadores e máscara de sinais, alarme, `sys.path`, módulos e o prazo guardado. O mesmo vale depois de um prazo estourado.

No sentido contrário, uma troca feita pelo pai na biblioteca padrão chega ao filho. Pela leitura, nenhum teste chama os auxiliares trocados com uma dessas trocas ativa que mude o resultado.

### O preparo montado uma vez é alterado?
Não. A foto do modelo (conteúdo, permissão e links) foi comparada depois de cada um dos 27 testes de `HookPrePush` e `PreEnvioDoModelo`, sem diferença. A cópia é igual ao preparo direto nos 94 caminhos, nos dois ramos, e não guarda o caminho do modelo. Os testes que conferem o `forge-init` seguem a rodá-lo direto.

### Diferença pequena, aceita
`BugDoQaSemConferida` rodava com `-I`, que também tira a pasta do script do `sys.path`; no fork ela está lá. As outras classes de `tests/test_selo_e_entrega.py` seguem com `-I` e cobrem esse caso.

### O que foi conferido
- Comparação por `ast` de base e head: 736 testes nos dois; só dois métodos de teste mudam, na linha da chamada.
- Verdes aqui: os testes do apoio de fork, `FerramentaSemGitHerdado`, `DecisaoAncora` e `BugDoQaSemConferida` (35), além dos 27 acima.
- Nenhuma spec de `tests/mutantes/` muda linha de `tests/test_forge.py`.
- A junção simulada com a develop atual não tem conflito.
- Regras de leitura do `docs/engineering/praticas.md`: duplicação no A2; nomes, tamanho das funções, regras com ID e ADRs sem ressalva. A segurança tem parecer próprio.

### O que não foi conferido
O ganho de tempo é a medição do autor (20,8% de processador); não foi refeita aqui. As specs antigas que usam testes deste módulo não rodaram com a mudança, como o PR declara.
