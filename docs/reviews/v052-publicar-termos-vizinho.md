---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-termos-vizinho
commit: 72597da9dfbce49fbf9d12d5e0b7e4d3a6cf4c45
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, PR 2122 (E900.1974, parecer da E900.1976)

## Parecer
Aprovado, sem achados. Uma linha na montagem do teste e o fragmento; nenhuma linha da ferramenta muda.

afrouxamento real: não. Nenhum teste, asserção, recusa ou mutante saiu ou mudou. A linha só fixa de onde o módulo é carregado no teste.

### Os pontos do brief
- **Ataca a causa:** o `forge_pareceres` ficava em `sys.modules` com o caminho da pasta temporária do primeiro teste que o carregava. Apagada a pasta, o `forge-copia` ao lado dele não era mais achado. Carregado antes da troca, o módulo aponta para o `bin` do repositório, que não some.
- **Não muda o que os testes provam:** o `bin` da pasta temporária já era um link para o do repositório, então o código carregado é o mesmo. A lista de termos, o detector e o endereço do manifesto são lidos pelo `PLUGIN` do `forge-check`, que segue trocado.
- **A ferramenta trocada segue decidindo:** os termos dos testes são inventados e só existem na lista temporária, e a recusa acontece. Estragar essa lista ou o detector dela recusa (T7), e trocar o endereço do manifesto dela faz o clone contar como projeto (T8).

### O que conferi
- `python3 -m unittest -q tests.test_publicar_termos`, sozinho, na base `94e5d5d8`: 16 testes, 3 falhas, todas por `FileNotFoundError` na leitura do `bin/forge-copia` (`test_t1_palavra_parecida_passa`, `test_t3_develop_sem_o_arquivo_fica_a_da_ferramenta`, `test_t8_projeto_segue_como_hoje`).
- O mesmo comando no head: 16 testes verdes.
- CI do head: suíte (10 partes), instalação, verificações longas, teto de pulados e conferência da catraca verdes.
- Mutação: o job do CI passou sem rodar mutante, porque o diff não traz spec ("sem spec de mutação no diff: nada a provar"). Os mutantes da `v049-publicar-termos` não foram rodados de novo; a conclusão acima vem da leitura e dos testes.

- ci: 72597da9dfbce49fbf9d12d5e0b7e4d3a6cf4c45 verde
