---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-interrompida
commit: 2b655b2896cd7a2e562384510a68bd018bdc1ca3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v052, remoção de cópia interrompida (PR 1921, E900.561)

- ci: 2b655b2896cd7a2e562384510a68bd018bdc1ca3 verde

## Parecer
**Aprovado**, sem achados. A sobra só é terminada com a marca `-ok`, dada depois da reconferência e logo antes de apagar. Toda outra pasta volta ao nome e passa pela conferência normal. A cópia limpa continua saindo, na mesma passada.

afrouxamento real: não. Nenhuma trava sai: a sobra que saía sem conferir passa a ser conferida, e o `limpar` da worktree ganha uma reconferência que não existia. O `commits=False` do `sujeira` só vale nessa reconferência nova; as conferências de antes seguem contando o commit fora da origem.

Diferença de saída, sem perda: arquivo ou link sem a marca no `.lixo/` era falha (código 1) a cada passada; agora é só listado, com código 0.

### Perguntas do brief
**Os três casos escritos depois do código falham sem o conserto?** Dois falham na base; o terceiro, não. O brief não os nomeia: tomei os três do arquivo cujo nome não traz número de caso.

| Caso | Com o `bin/forge-copia` da base |
|---|---|
| `test_sobra_que_nao_volta_a_nome_nenhum_espera_e_conta_como_falha` | vermelho: a sobra é apagada |
| `test_limpar_reconfere_a_worktree_depois_da_troca_de_nome` | vermelho nos três subcasos: a worktree é apagada |
| `test_limpar_com_commit_feito_na_janela_sai_e_o_commit_segue_na_branch` | **verde**: na base não há reconferência que segure a worktree |

O terceiro não prova o defeito: guarda que a reconferência nova não segure demais. Quem o prova é o mutante declarado para a guarda `if commits:` do `sujeira`, que apliquei à mão: vermelho, com "tem commit fora da origem". Por isso não é achado. Os outros nove testes do arquivo também ficam vermelhos na base.

**Os dois testes renomeados e os dois mutantes realinhados provam o mesmo?** Sim.
- `test_a9_lixo_antigo_e_terminado_e_nao_conta_como_copia` e `test_sobra_do_lixo_em_uso_espera`: só muda o nome da sobra montada, e as afirmações são as mesmas. Com o sufixo, eles seguem no ramo que apaga, o que provavam antes.
- Em `tests/mutantes/v0479-limpeza-fim-item.json`, a troca continua sendo `if worktree` por `if not worktree`; o trecho só ganhou a linha nova. Em `tests/mutantes/v049-copia-varrer-apagar-3.json`, só entrou o argumento `casa`. O job de mutação das duas specs está verde.

**O segundo arquivo de mutantes é legítimo?** Sim. São 16 mutantes e o limite é 8 por arquivo; `v052-copia-interrompida-2.json` é o nome que a regra prevê, e os oito dele cobrem guardas do `terminar_lixo`, do `limpar` e do `sujeira`.

### Conferido por leitura
- A marca é conferida só no fim do nome, e a primeira troca de nome acaba sempre na época: cópia chamada `x-ok` não a imita.
- Erro na reconferência ou ao dar a marca deixa a sobra sem marca, e a passada seguinte a devolve.
- Uma varredura que rode junto com o `limpar` pode devolver a worktree ao nome no meio; dar a marca então falha, e nada é apagado.
- Tamanho: 59 linhas a mais e 16 a menos em `bin/forge-copia`, um comportamento, dentro do limite.

### Testes e CI
- `tests.test_forge_copia_interrompida` e `tests.test_forge_copia_varrer` no head: 147 testes, OK.
- Sonda própria, com repositório fictício: worktree com administração de mais de um dia e disco cheio na reconferência. Com escrita, volta e fica com o arquivo; limpa, volta e sai na passada seguinte, com a administração.
- `tests.test_forge_copia_em_uso`, também tocado, não rodou aqui: vale o CI.
- CI do head: verde, com as 10 partes da suíte, a instalação, a catraca e a mutação das quatro specs do diff. Só `bateria (espera parecer)` está pendente.

### Não verificado
`SIGKILL`, queda de energia e `git worktree prune` entre a interrupção e a passada seguinte, como o PR já declara.
