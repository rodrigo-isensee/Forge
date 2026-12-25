---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-init-link-fora-do-modelo
commit: 7641a410b35d302b457e74b36b6968fd3de94550
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, forge-init recusa link nos arquivos gravados fora do modelo (E900.121, PR 1750)

## Achados
- A1 (recomendado) bin/forge-init:189 · a pasta de estado é conferida por um arquivo de amostra com `0`; `recusar_link ".forge/run" 1` percorre os mesmos trechos, dá a mesma mensagem e dispensa a explicação do comentário e o último mutante da spec
- A2 (recomendado) tests/test_forge.py:976 · nada cobra a conferência de um arquivo novo gravado fora do modelo; um teste que compare o que o `forge-init` cria, menos o modelo, com a lista conferida falharia no dia em que a lista ficasse para trás

## Sondas

## Parecer
**Aprovado.** Faz o que a etapa pede, com 9 linhas em `bin/forge-init`, reusando a função de recusa que já existia. Os dois achados não seguram a entrega.

afrouxamento real: não. Comparado com a develop, nenhuma recusa saiu nem mudou de alcance; só entraram recusas novas, antes da primeira gravação.

- ci: 7641a410b35d302b457e74b36b6968fd3de94550 verde

### As chamadas estão no lugar certo e na forma mais simples?
- **Lugar: sim.** Ficam junto das conferências do modelo e antes do laço que grava, por isso "Nada foi mudado" é verdade. Os testes comparam o projeto e o alvo antes e depois.
- **Alcance: certo.** Com `--sem-versionar` o arquivo de ignorar não é gravado e não é conferido; a config é regravada e é conferida. Sem esse modo, a config por link só é mantida, e com `--forcar` o laço do modelo já a recusava.
- **Forma: quase.** Só a linha da pasta de estado pode ser mais direta (A1). A equivalência foi vista por leitura da função, não executada.

### Vale uma guarda só para gravações futuras?
No código, é exagero agora: trocar todas as gravações por uma função única mexeria em muito mais do que estes quatro caminhos. O custo baixo está no teste (A2), que cobra a lista sem mudar o programa.

### Os seis mutantes caem pela guarda que dizem provar?
Sim. A perna de mutação desta spec está verde no CI deste commit, e ela reprova com sobrevivente. Por leitura, a causa da queda é a declarada:

| Guarda | Por que o teste cai |
|---|---|
| arquivo de ignorar, arquivo de versão, pasta de estado, config | sem a chamada, o comando não sai com código 2 antes de gravar, e o teste exige o código, a mensagem e nada mudado |
| escolha pelo modo `--sem-versionar` | com a condição trocada, o arquivo de ignorar passa a ser recusado num modo que não o grava; cai no caso dele em `test_link_por_onde_nada_e_gravado_segue_aceito` |
| arquivo final dentro da pasta de estado segue mantido | com a conferência estrita, o caso do `agentes.json` por link passa a ser recusado; cai no caso dele do mesmo teste |

Os dois últimos dividem um teste, mas cada um cai num caso próprio (`subTest`).

### Corpo do PR e fragmento
- Dizem o que o código faz, sem caminho de ataque.
- Os dois avisam que o arquivo de versão por link passa a ser recusado. O corpo traz ainda o código 2, e o fragmento diz como resolver.
- O arquivo de versão por link é recusado também quando nada seria gravado nele. É mais estrito que o necessário, mas simples e avisado.

### O que rodei
- `python3 -m unittest tests.test_forge.ForgeInit -k link`: 6 testes, OK.
- `gh pr checks 1750`: tudo verde ou pulado por desenho; pendente só `bateria (espera parecer)`.
- Mutação e suíte inteira: só no CI.
