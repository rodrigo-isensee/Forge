---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-piso-do-forge
commit: 085ad8e109d003485e4dadd122caa503611eec17
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, PR 1747 (E900.108, parecer da E900.125)

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:166 · O `e_o_forge` roda com o limite de 5 s do `git()`, pensado para hook. Com um git que leva 8 s, o clone do Forge saiu `fim=erro` (reproduzido). Suba o limite no módulo carregado, como faz `bin/forge_controle.py` (60 s).
- A2 (recomendado) changelog.d/v052-vigia-piso-do-forge.md:2 · "Nos projetos nada muda" não vale para o projeto que é plugin: com o git sem resposta, ele agora sai `fim=erro` (reproduzido). O corpo do PR diz isso; o fragmento e a mensagem do commit, não.
- A3 (recomendado) bin/forge-vigiar-ci:41 · A lista repete `CHECKS_EXIGIDOS_DO_FORGE`, mas o `forge-check` já está carregado quando ela é usada. Leia a constante do módulo, sem o nome do workflow, e a cópia e o teste que compara as duas deixam de ser precisos.

## Parecer
Aprovado. O código faz o que a E900.108 pede: no clone do Forge, com o ruleset e a proteção vazios, a falta de qualquer um dos três checks segura o vigia. Um comportamento só, dentro do teto de tamanho.

afrouxamento real: não. Comparado com a develop, o conjunto de exigidos só cresce, e o caminho novo de saída é erro, nunca verde. Nenhum check, teste ou regra sai.

### As perguntas do brief
**1. Carregar o `forge-check` como módulo é o caminho certo?** Sim.
- **Custo:** a carga levou 0,025 s, com o bytecode já em cache, e acontece uma vez por execução. Repositório sem manifesto de plugin nem chega a carregá-lo.
- **Acoplamento:** é o mesmo carregador de `forge_controle.py`, `forge_erros.py` e `forge_patch.py`. O vigia passa a decidir pela mesma função que o `forge-check` usa para somar o piso, e os dois não divergem.
- **Alternativa:** o `e_o_forge` de `forge_pareceres.py` é mais leve, mas não olha a cópia principal nem a prova do doutor. Usá-lo aqui daria duas respostas para a mesma pergunta.
- **O que melhorar:** aproveitar a carga para ler também a lista (A3) e ajustar o limite do git (A1).

**2. O `fim=erro` com o git sem resposta, também num projeto que é plugin, é aceitável?** Sim. Não saber se a cópia é o Forge não pode virar verde. O custo no projeto é baixo: só atinge quem tem manifesto de plugin, a mensagem diz o motivo e basta rodar de novo. O caso mais provável não é a falta do git, é a máquina carregada passar dos 5 s, inclusive no próprio Forge (A1). Se o git responde com erro, o piso vale no clone do Forge, que é o lado seguro.

**3. Os mutantes caem pela guarda que dizem provar?** Sim, pela leitura de cada troca contra o teste declarado; o job de mutação das specs do diff está verde no CI.
- **Guarda do manifesto, provada por `test_sem_git_no_path_nao_grava`:** cai pelo motivo certo. O teste usa um repositório sem manifesto e sem git no PATH. Sem a guarda, o vigia chama o `e_o_forge`, que ali levanta `FileNotFoundError` (reproduzido), e a saída vira `fim=erro` com 2, onde o teste espera verde com 0. Ele prova a metade "sem o manifesto"; a metade "fora de repositório" tem mutante próprio.
- **Guardas do `piso is None` e do `topo is None`:** caem por exceção de tipo, não por um verde falso. O teste declarado passa pelo ramo certo nas duas, então a prova vale.
- **As demais** (soma do piso, só no Forge, os três nomes, git sem resposta, subpasta) caem pela saída ou pelo número de leituras que o teste confere.

**4. O corpo do PR e o fragmento dizem o que o código faz?** O corpo, sim: descreve o piso, a saída de erro, o alcance no projeto que é plugin e o que não foi verificado. O fragmento está certo no principal e incompleto na última frase (A2).

### O que conferi
- `tests.test_vigiar_ci`: 51 testes, todos verdes.
- Sondas em repositórios de brinquedo (Forge, outro plugin, sem manifesto e projeto marcado), com o git normal, ausente, saindo com 128 e lento: o piso só valeu no Forge, e a dúvida nunca deu verde.
- CI do head: suíte, mutação, instalação e catraca verdes.
- Não verificado: o log da mutação, mutante a mutante (li só o resultado do job), e o vigia num PR real com o ruleset vazio.

- ci: 085ad8e109d003485e4dadd122caa503611eec17 verde
