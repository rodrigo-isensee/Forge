---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-contribuicao-git-neutro
commit: e10aebd39d220cdddfbc91cb16cf7b795efd8563
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (PR 1722, conferência da contribuição, E1.3846)

- ci: e10aebd39d220cdddfbc91cb16cf7b795efd8563 verde

## Gatilhos
Gatilhos: controle do Forge (`scripts/verificar-contribuicao.sh`, chamado pelo `.githooks/pre-push` e pelo CI).

## Conclusão
Aprovado, sem achado. Li o diff inteiro, o script inteiro e quem o chama (`.githooks/pre-push:364` e `.github/workflows/ci.yml:642`).

**Algum segredo da contribuição que hoje é achado passa a escapar?** Não. Padrões, exceções e leitura do nome e da linha não mudaram; muda só uma opção da leitura do diff (`scripts/verificar-contribuicao.sh:40`). Na configuração padrão, a do CI, o resultado é o mesmo. Com uma configuração fora do padrão, a versão anterior lia também conteúdo de outro repositório; esse conteúdo não vai no PR e deixou de ser lido.

**A leitura ficou inteira no próprio repositório?** Sim, nas duas leituras do script. A das linhas adicionadas passou a fixar a opção (linha 40); a dos nomes (linha 37) não lê conteúdo, e conferi que ela não sai do repositório.

**A conferência segue apontando os mesmos achados num diff comum?** Sim: segredo, caminho pessoal e `.env`, com o mesmo arquivo, a mesma linha e o mesmo código de saída.

**afrouxamento real: não.** Nenhuma regra, padrão, limiar ou teste protegido foi afrouxado, e o que o PR publica segue conferido por inteiro. O mapa de `bin/forge-testes` só ganhou um teste.

## Provas executadas
- Script da base contra o do head, num repositório descartável com segredo, caminho pessoal, `.env`, `.env.example`, arquivo binário, nome com acento e espaço, linha apagada e a marca de exemplo: 5 achados iguais nos dois, sem valor exibido. Repetido em 7 configurações da cópia: iguais em 6; a sétima é a diferença descrita na conclusão.
- `tests.test_contribuicao_git_neutro` e `tests.test_pre_push_segredo`: 12 testes verdes na minha cópia.
- CI deste commit (run 51584236332): suíte verde nas 10 partes e a mutação da spec do item verde. O único check pendente é o que espera os pareceres.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. O diff não toca dependência, workflow nem credencial. Não rodei varredor de segredos nesta revisão; li o diff e não vi segredo (o token do teste é montado e fictício).
