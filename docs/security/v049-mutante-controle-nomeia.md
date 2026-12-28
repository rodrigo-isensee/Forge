---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-controle-nomeia
commit: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (PR 1911, o controle vermelho diz quais testes caíram, E1.4321)

Diff lido inteiro: `6430cd18..1744fb0e` (5 arquivos). Sem achado.

- ci: 1744fb0e664ac7eefcc36c6a0fc774d7a2602063 verde

CI do head lido no PR: suíte 1 a 10, bateria (passos, pareceres, verificações longas), instalação, teto de pulados, mutação da spec do diff, catraca e catraca (conferência), todos verdes; pendente só `bateria (espera parecer)`.

afrouxamento real: não. A linha impressa cresce; a decisão entre controle vermelho, sem veredito e a sequência para o mutante segue a mesma, com a mesma saída 2, e nenhuma asserção, trava ou regra saiu.

## Nome de teste na saída
O nome do teste vem do código do PR e passa a aparecer na saída da ferramenta e no registro do CI.

- **Controle e sequência de terminal:** `bin/forge-mutante:404` passa cada id por `sem_controle` (`:1001`), que troca por `?` os caracteres das categorias de controle, formato (bidi e largura zero) e substituto, e os separadores de linha e de parágrafo. Sonda local com esses caracteres: a saída fica numa linha só, sem sequência ativa. O id não forja uma segunda linha de veredito.
- **Tamanho:** até 5 ids de 120 caracteres, mais a contagem do resto (`:397`, `:407`). Sonda com 20 ids de 100 mil caracteres: 643 caracteres na saída. A limpeza vem antes do corte.
- **Quem lê a linha:** `scripts/placar-mutacao.py:37` ancora a classe no começo da linha, então um id com texto de outra classe não muda a contagem (sondado). `scripts/anotar-motivo.py` limpa, corta e escapa o texto antes de anotar. O id nunca abre a linha, que começa pelo id do mutante, de formato fechado.
- **Dado exposto:** só o id entra. A mensagem da asserção e a descrição do subteste não entram (`addSubTest` anota o teste, não o subteste).

## Veredito do controle
`bin/forge-mutante:1667` guarda o estado e a lista no mesmo texto, separados por quebra de linha, e `:1669` os separa antes de qualquer comparação. Os estados de sucesso, prazo e sem registro não têm quebra de linha e seguem iguais; o vermelho volta a ser comparado pelo valor exato. O controle reusado mostra a mesma lista sem nova execução.

A lista exata de `tests/test_testes_tocados.py` ganhou o módulo novo e continua comparada por igualdade.

Teste rodado: `tests/test_mutante_controle_nomeia.py`, 10 testes OK. Os casos de abuso (caractere de controle, largura e quantidade) estão nele, e cada limite tem mutante em `tests/mutantes/v049-mutante-controle-nomeia.json`.

## Gatilhos
Gatilhos: controles do Forge (ferramenta de mutação usada no CI)

## Achados

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste novo e a sonda local da função nova. A suíte e a mutação são as do CI. Falta no PATH o gitleaks (lacuna); o diff não traz segredo, dependência nem workflow.
