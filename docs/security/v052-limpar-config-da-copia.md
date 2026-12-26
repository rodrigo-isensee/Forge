---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-config-da-copia
commit: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052-limpar-config-da-copia (PR 1805, E900.420)

Gatilhos: segredos e configuração (o motivo impresso pode repetir credencial da config)

- ci: cdcfcfa6d5bc39e0cb5e2be48405b39f032ab2cd verde

afrouxamento real: não. O `limpar` passa a segurar mais cópias, e nada que ficava passa a sair. Nos testes, o caso do recorte e o do fechamento foram divididos em dois, com as conferências da base mantidas.

## Achados
- A1 (bloqueante) bin/forge-copia:1575 · o motivo imprime a chave inteira, e a chave de seção com endereço pode trazer credencial no próprio nome. Reproduzido: o `limpar` passa a mostrá-la (na develop, não). Trocar por `***` a subseção que tenha `://`, com teste no `limpar` e no `varrer`.
- A2 (recomendado) bin/forge-copia:1143 · a config é lida antes do status e relida antes de apagar, mas não entre a consulta do PR mesclado ao `gh` e a busca na rede. Reler com `config_fora` nesse ponto quando a rede roda na cópia, com teste no molde do G4.

## Sondas
- S1 · `git config url.https://u:<valor>@h.invalid/.insteadOf https://h.invalid/` na cópia e `forge-copia limpar <cópia>` · espera: rc 2, sem `<valor>` na saída · obtido: rc 2, com `<valor>` dentro da chave impressa

## Respostas do brief
- **Sobra git na cópia antes da conferência da config? Não**, no `limpar` e no `varrer`. Pelo rastro do git: no `limpar`, antes da config só roda `rev-parse --show-toplevel`, que não lê a árvore, o índice nem o remoto; no `varrer`, a config é o primeiro. O `--entregues` não muda: usa a sombra.
- **E na releitura antes de apagar? Não.** `config_fora` vem antes da segunda `sujeira` (`bin/forge-copia:1300`). A ressalva é o intervalo do A2, dentro da primeira conferência.
- **A mensagem mostra a chave sem mostrar o valor?** O valor, não: `core.hookspath` sai sem ele no `limpar`. Mas a chave pode carregar credencial (A1).
- **A busca do PR entra em submódulo? Não.** `--no-recurse-submodules` vale no `limpar` e no `varrer`, provado nos casos S2, S3 e S5.
- **Fechamento:** a worktree cujo principal tem chave fora da lista fica, com a limpeza pendente (código 3). É o lado seguro; o custo está declarado no PR.

## Detalhe dos achados
- A1: severidade média, esforço P, dono `python-backend`. A saída do `limpar` e do `forge-fechar` vai para a tela, para o registro da sessão e para relatórios. Na worktree, a chave pode ser a do principal. A correção em `config_da_copia` cobre os dois comandos; as chaves sem endereço, como `filter.f.clean`, seguem inteiras.
- A2: severidade baixa, esforço P, dono `python-backend`. Não é regressão: na develop o `limpar` não lia a config em momento nenhum.

## Provas e ferramentas
- CI do head: suíte (10 partes), mutação da spec do PR, instalação e catraca verdes; só `bateria` espera o parecer.
- Rodado aqui: `ConfigDaCopia`, `MarcaNoIndice` e `test_fechar_git_neutro` (75 testes, OK), e sondas em repositório de brinquedo, com a S1 também no `bin/` da base.
- Riscos aceitos: nenhum. Ferramenta que faltou: nenhuma.
