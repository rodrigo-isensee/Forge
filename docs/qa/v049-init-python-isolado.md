---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-init-python-isolado
commit: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, E1.3463 (PR 1681), todo `python3` do `forge-init` isolado

Etapa E1.3472. Aprovado. Afrouxamento real: não. As 7 linhas mudadas só ganham `-I`, e o diff só acrescenta testes, spec de mutação e fragmento.

- ci: 09a604c8df1b0e8585b9a2b99ae3306bc888f9e2 verde

Lido nos check-runs do sha revisado: 10 partes da suíte, verificações longas, teto de pulados, instalação, catraca e mutação da spec do diff concluídos com sucesso.

## Achados

## Critério → teste → resultado
| Critério (E1.3463) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Módulo plantado na pasta do projeto não é executado | `ForgeInit.test_modulo_plantado_na_pasta_corrente_nao_e_importado` e ensaio à mão | novo, existente, `--sem-versionar` | passou |
| Módulo no `PYTHONPATH` não é executado | `ForgeInit.test_modulo_plantado_no_pythonpath_nao_e_importado` e ensaio à mão | idem, com `sitecustomize` | passou |
| Nenhuma chamada sem `-I` | `ForgeInit.test_toda_chamada_do_python_e_isolada` | mínimo de 9 chamadas | passou |
| Resultado igual ao da develop sem plantio | ensaio à mão | com e sem credencial, `--forcar`, `LC_ALL` C e POSIX | passou |

## Cenários e resultado real

### Ensaio à mão (base `bdc2e194`, head `09a604c8`, pasta temporária e HOME próprios)
36 execuções: projeto novo, existente (com `settings.json`, `CLAUDE.md` e `.gitignore` próprios) e `--sem-versionar`; sem e com credencial (`bwrap` presente); sem plantio, plantio na pasta corrente e no `PYTHONPATH`. Comparação com a base sem plantio: código de saída, conteúdo e modo de cada arquivo (com o `.git/info/exclude`), saída e `core.hooksPath`.

| Plantio | Base | Head |
|---|---|---|
| nenhum | sai 0 | sai 0, 46 arquivos, sem diferença |
| pasta corrente | sai 97, executa o plantado (`json`, `copy`) e deixa o projeto pela metade | sai 0, nada executado, sem diferença |
| `PYTHONPATH` | sai 2, executa o plantado (`sitecustomize`, `re`) | sai 0, nada executado, sem diferença |

O `PYTHONPATH` foi repetido em 6 execuções sem o ruído de `encodings.py` e `os.py` da primeira lista, que derrubava o interpretador da base antes de marcar.

À parte, base e head: nome e descrição acentuados em `LC_ALL=C` e `LC_ALL=POSIX`, e `--forcar` em projeto já iniciado: arquivos e saída iguais. Com `PYTHONHOME` inválido, a base sai 2 e o head conclui.

### Vermelho antes do verde
`bin/forge-testes --vermelho bdc2e194a4fb048b2b4e87188f0e1ce67d9c0cf6 --modulos test_forge.ForgeInit` (head local `19351b146`, que só soma o parecer de review ao sha revisado):

```
vermelho: base=bdc2e194a4fb head=19351b146d5d módulos=test_forge.ForgeInit (restrito por --modulos)
revertidos à base: bin/forge-init, changelog.d/v049-init-python-isolado.md, docs/reviews/v049-init-python-isolado.md
mantidos no HEAD: tests/mutantes/v049-init-python-isolado.json, tests/test_forge.py
tests.test_forge.ForgeInit.test_modulo_plantado_na_pasta_corrente_nao_e_importado · H=ok · B=falha · prova (asserção)
tests.test_forge.ForgeInit.test_modulo_plantado_no_pythonpath_nao_e_importado · H=ok · B=falha · prova (asserção)
tests.test_forge.ForgeInit.test_toda_chamada_do_python_e_isolada · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=15; prova (asserção)=3
```

Os 18 testes da classe passam no head.

### Mutação (CI do sha revisado, check `mutação (specs do diff)`)
Spec `tests/mutantes/v049-init-python-isolado.json`, conferida contra o diff: um mutante por linha mudada, 7 de 7. Cada um tira o `-I` da linha, e todos morreram: `bin/forge-init:36`, `:94`, `:143`, `:212`, `:228`, `:250` e `:272`.

## Limites
- Os links simbólicos do destino são a outra fatia do cartão e não foram testados.
- O alcance do teste estrutural já está no A1 do review (`docs/reviews/v049-init-python-isolado.md`); não o repito como achado.
